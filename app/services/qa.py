"""
问答服务 - 基于RAG的文档问答
"""
from typing import List, Dict, Optional
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from loguru import logger

from app.config import settings
from app.services.storage import StorageService


class QAService:
    """问答服务"""
    
    def __init__(self, storage_service: StorageService):
        self.storage = storage_service
        self.llm = ChatOpenAI(
            model=settings.llm_model,
            temperature=settings.temperature,
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url
        )
    
    def answer(self, question: str, document_ids: Optional[List[str]] = None, 
               top_k: int = 5) -> Dict:
        """
        回答用户问题
        
        Returns:
            {
                'answer': str,
                'sources': list,
                'confidence': float,
                'document_ids': list
            }
        """
        try:
            # 1. 检索相关文档片段
            similar_docs = self.storage.search_similar(
                question, 
                top_k=top_k,
                document_ids=document_ids
            )
            
            if not similar_docs:
                return {
                    'answer': '抱歉，未找到相关的文档信息。',
                    'sources': [],
                    'confidence': 0.0,
                    'document_ids': []
                }
            
            # 2. 构建上下文
            context = self._build_context(similar_docs)
            
            # 3. 生成答案
            answer = self._generate_answer(question, context)
            
            # 4. 提取相关文档ID
            doc_ids = list(set([
                doc['metadata'].get('document_id') 
                for doc in similar_docs 
                if doc['metadata'].get('document_id')
            ]))
            
            # 5. 计算置信度（简单实现）
            confidence = self._calculate_confidence(similar_docs)
            
            # 6. 保存查询历史
            self.storage.save_query_history(
                question=question,
                answer=answer,
                document_ids=doc_ids,
                confidence=confidence
            )
            
            return {
                'answer': answer,
                'sources': [
                    {
                        'content': doc['content'][:200] + '...',
                        'document_id': doc['metadata'].get('document_id'),
                        'chunk_index': doc['metadata'].get('chunk_index'),
                        'distance': doc.get('distance')
                    }
                    for doc in similar_docs[:3]  # 只返回前3个来源
                ],
                'confidence': confidence,
                'document_ids': doc_ids
            }
        
        except Exception as e:
            logger.error(f"问答服务失败: {e}")
            return {
                'answer': f'处理问题时发生错误: {str(e)}',
                'sources': [],
                'confidence': 0.0,
                'document_ids': []
            }
    
    def _build_context(self, similar_docs: List[Dict]) -> str:
        """构建上下文"""
        context_parts = []
        for i, doc in enumerate(similar_docs, 1):
            context_parts.append(f"[文档片段 {i}]\n{doc['content']}\n")
        return '\n'.join(context_parts)
    
    def _generate_answer(self, question: str, context: str) -> str:
        """生成答案"""
        prompt = f"""你是一个专业的文档问答助手。请基于以下文档内容回答用户的问题。

文档内容：
{context}

用户问题：{question}

请根据文档内容回答问题，要求：
1. 答案要准确、简洁
2. 如果文档中没有相关信息，请明确说明
3. 可以引用具体的数字、日期等关键信息
4. 如果涉及多个文档片段，请综合回答

答案：
"""
        
        response = self.llm.invoke(prompt)
        return response.content.strip()
    
    def _calculate_confidence(self, similar_docs: List[Dict]) -> float:
        """计算置信度"""
        if not similar_docs:
            return 0.0
        
        # 基于距离计算置信度（距离越小，置信度越高）
        distances = [doc.get('distance', 1.0) for doc in similar_docs]
        avg_distance = sum(distances) / len(distances)
        
        # 将距离转换为置信度（0-1之间）
        confidence = max(0.0, min(1.0, 1.0 - avg_distance))
        
        # 如果有多个相关片段，提高置信度
        if len(similar_docs) >= 3:
            confidence = min(1.0, confidence * 1.1)
        
        return confidence

