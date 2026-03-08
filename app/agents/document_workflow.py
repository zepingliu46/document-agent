"""
文档处理工作流 - LangGraph 编排
"""
from typing import TypedDict, Annotated, Literal
from langgraph.graph import StateGraph, END
from loguru import logger

from app.processors.parser import DocumentParser
from app.processors.ocr import OCRProcessor
from app.processors.layout import LayoutAnalyzer
from app.processors.extractor import InformationExtractor
from app.services.classification import DocumentClassifier
from app.services.summarization import DocumentSummarizer
from app.services.storage import StorageService


class DocumentState(TypedDict):
    """文档处理状态"""
    document_id: str
    file_path: str
    filename: str
    file_type: str
    
    # 处理步骤
    parsed: bool
    ocr_processed: bool
    layout_analyzed: bool
    classified: bool
    extracted: bool
    summarized: bool
    vectorized: bool
    
    # 处理结果
    text: str
    metadata: dict
    layout: dict
    document_type: str
    category: str
    extracted_fields: dict
    summary: str
    
    # 错误信息
    error: str
    needs_ocr: bool
    status: str  # pending, processing, completed, failed


class DocumentWorkflow:
    """文档处理工作流"""
    
    def __init__(self, storage_service: StorageService):
        self.parser = DocumentParser()
        self.ocr = OCRProcessor()
        self.layout_analyzer = LayoutAnalyzer()
        self.extractor = InformationExtractor()
        self.classifier = DocumentClassifier()
        self.summarizer = DocumentSummarizer()
        self.storage = storage_service
        
        # 构建工作流图
        self.workflow = self._build_workflow()
    
    def _build_workflow(self) -> StateGraph:
        """构建工作流图"""
        workflow = StateGraph(DocumentState)
        
        # 添加节点（注意：节点名称不能与状态字段名称相同）
        workflow.add_node("parse", self._parse_node)
        workflow.add_node("ocr", self._ocr_node)
        workflow.add_node("analyze_layout", self._layout_node)  # 改为 analyze_layout，避免与 state['layout'] 冲突
        workflow.add_node("classify", self._classify_node)
        workflow.add_node("extract", self._extract_node)
        workflow.add_node("summarize", self._summarize_node)
        workflow.add_node("vectorize", self._vectorize_node)
        workflow.add_node("save", self._save_node)
        
        # 设置入口点
        workflow.set_entry_point("parse")
        
        # 条件路由：是否需要OCR（从parse节点直接判断）
        workflow.add_conditional_edges(
            "parse",
            self._should_ocr,
            {
                "yes": "ocr",
                "no": "analyze_layout"  # 更新节点名称
            }
        )
        
        workflow.add_edge("ocr", "analyze_layout")  # 更新节点名称
        workflow.add_edge("analyze_layout", "classify")  # 更新节点名称
        workflow.add_edge("classify", "extract")
        workflow.add_edge("extract", "summarize")
        workflow.add_edge("summarize", "vectorize")
        workflow.add_edge("vectorize", "save")
        workflow.add_edge("save", END)
        
        return workflow.compile()
    
    def _parse_node(self, state: DocumentState) -> DocumentState:
        """解析节点"""
        try:
            logger.info(f"开始解析文档: {state['filename']}")
            result = self.parser.parse(state['file_path'])
            
            state['text'] = result.get('text', '')
            state['metadata'] = result.get('metadata', {})
            state['needs_ocr'] = result.get('needs_ocr', False)
            state['parsed'] = True
            state['status'] = 'processing'
            
            logger.info(f"文档解析完成: {state['filename']}")
            return state
        
        except Exception as e:
            logger.error(f"文档解析失败: {e}")
            state['error'] = str(e)
            state['status'] = 'failed'
            return state
    
    def _should_ocr(self, state: DocumentState) -> Literal["yes", "no"]:
        """判断是否需要OCR"""
        if state.get('needs_ocr') or not state.get('text') or len(state.get('text', '')) < 100:
            return "yes"
        return "no"
    
    def _ocr_node(self, state: DocumentState) -> DocumentState:
        """OCR节点"""
        try:
            logger.info(f"开始OCR处理: {state['filename']}")
            
            # 获取需要OCR的图片
            parse_result = self.parser.parse(state['file_path'])
            images = parse_result.get('images', [])
            
            ocr_texts = []
            for img_info in images:
                if img_info['type'] == 'pdf_page':
                    ocr_result = self.ocr.extract_text(
                        state['file_path'], 
                        page_num=img_info.get('page')
                    )
                else:
                    ocr_result = self.ocr.extract_text(img_info['path'])
                
                ocr_texts.append(ocr_result.get('text', ''))
            
            # 合并OCR文本
            if ocr_texts:
                ocr_text = '\n'.join(ocr_texts)
                state['text'] = (state.get('text', '') + '\n' + ocr_text).strip()
            
            state['ocr_processed'] = True
            logger.info(f"OCR处理完成: {state['filename']}")
            return state
        
        except Exception as e:
            logger.error(f"OCR处理失败: {e}")
            state['error'] = f"OCR处理失败: {str(e)}"
            # 继续处理，不中断流程
            state['ocr_processed'] = True
            return state
    
    def _layout_node(self, state: DocumentState) -> DocumentState:
        """布局分析节点"""
        try:
            logger.info(f"开始布局分析: {state['filename']}")
            layout = self.layout_analyzer.analyze(
                state.get('text', ''),
                state.get('metadata', {})
            )
            
            state['layout'] = layout
            state['layout_analyzed'] = True
            logger.info(f"布局分析完成: {state['filename']}")
            return state
        
        except Exception as e:
            logger.error(f"布局分析失败: {e}")
            state['layout'] = {}
            state['layout_analyzed'] = True
            return state
    
    def _classify_node(self, state: DocumentState) -> DocumentState:
        """分类节点"""
        try:
            logger.info(f"开始文档分类: {state['filename']}")
            classification = self.classifier.classify(
                state.get('text', ''),
                state.get('filename', '')
            )
            
            state['document_type'] = classification.get('category', 'other')
            state['category'] = classification.get('category_name', '其他')
            state['classified'] = True
            logger.info(f"文档分类完成: {state['document_type']}")
            return state
        
        except Exception as e:
            logger.error(f"文档分类失败: {e}")
            state['document_type'] = 'other'
            state['category'] = '其他'
            state['classified'] = True
            return state
    
    def _extract_node(self, state: DocumentState) -> DocumentState:
        """信息提取节点"""
        try:
            logger.info(f"开始信息提取: {state['filename']}")
            extracted = self.extractor.extract(
                state.get('text', ''),
                document_type=state.get('document_type')
            )
            
            state['extracted_fields'] = extracted
            state['extracted'] = True
            logger.info(f"信息提取完成: {state['filename']}")
            return state
        
        except Exception as e:
            logger.error(f"信息提取失败: {e}")
            state['extracted_fields'] = {}
            state['extracted'] = True
            return state
    
    def _summarize_node(self, state: DocumentState) -> DocumentState:
        """摘要生成节点"""
        try:
            logger.info(f"开始生成摘要: {state['filename']}")
            summary = self.summarizer.summarize(
                state.get('text', ''),
                document_type=state.get('document_type')
            )
            
            state['summary'] = summary
            state['summarized'] = True
            logger.info(f"摘要生成完成: {state['filename']}")
            return state
        
        except Exception as e:
            logger.error(f"摘要生成失败: {e}")
            state['summary'] = ''
            state['summarized'] = True
            return state
    
    def _vectorize_node(self, state: DocumentState) -> DocumentState:
        """向量化节点"""
        try:
            logger.info(f"开始向量化: {state['filename']}")
            vector_ids = self.storage.vectorize_document(
                state['document_id'],
                state.get('text', ''),
                metadata={
                    'document_type': state.get('document_type'),
                    'category': state.get('category'),
                    'filename': state.get('filename')
                }
            )
            
            state['vectorized'] = True
            logger.info(f"向量化完成: {state['filename']}, 向量ID数: {len(vector_ids)}")
            return state
        
        except Exception as e:
            logger.error(f"向量化失败: {e}")
            state['error'] = f"向量化失败: {str(e)}"
            state['vectorized'] = False
            return state
    
    def _save_node(self, state: DocumentState) -> DocumentState:
        """保存节点"""
        try:
            logger.info(f"开始保存文档: {state['filename']}")
            
            # 更新文档状态
            self.storage.update_document(state['document_id'], {
                'status': 'completed',
                'document_type': state.get('document_type'),
                'category': state.get('category'),
                'summary': state.get('summary'),
                'extracted_fields': state.get('extracted_fields'),
                'page_count': state.get('metadata', {}).get('page_count', 0),
                'is_vectorized': state.get('vectorized', False)
            })
            
            state['status'] = 'completed'
            logger.info(f"文档处理完成: {state['filename']}")
            return state
        
        except Exception as e:
            logger.error(f"保存文档失败: {e}")
            state['error'] = f"保存失败: {str(e)}"
            state['status'] = 'failed'
            return state
    
    def process(self, document_id: str, file_path: str, filename: str) -> DocumentState:
        """执行文档处理工作流"""
        # 初始化状态
        initial_state: DocumentState = {
            'document_id': document_id,
            'file_path': file_path,
            'filename': filename,
            'file_type': self.parser.detect_file_type(file_path),
            'parsed': False,
            'ocr_processed': False,
            'layout_analyzed': False,
            'classified': False,
            'extracted': False,
            'summarized': False,
            'vectorized': False,
            'text': '',
            'metadata': {},
            'layout': {},
            'document_type': '',
            'category': '',
            'extracted_fields': {},
            'summary': '',
            'error': '',
            'needs_ocr': False,
            'status': 'processing'
        }
        
        # 执行工作流
        try:
            final_state = self.workflow.invoke(initial_state)
            return final_state
        except Exception as e:
            logger.error(f"工作流执行失败: {e}")
            initial_state['error'] = str(e)
            initial_state['status'] = 'failed'
            return initial_state

