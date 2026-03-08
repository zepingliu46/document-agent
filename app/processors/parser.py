"""
文档解析器 - 支持多种格式
"""
import os
from typing import Dict, List, Optional, Tuple
from pathlib import Path
import PyPDF2
from docx import Document as DocxDocument
import openpyxl
from PIL import Image
from pdf2image import convert_from_path
import io
from loguru import logger

from app.config import settings


class DocumentParser:
    """文档解析器"""
    
    def __init__(self):
        self.supported_formats = {
            '.pdf': self._parse_pdf,
            '.docx': self._parse_docx,
            '.xlsx': self._parse_xlsx,
            '.xls': self._parse_xlsx,
            '.jpg': self._parse_image,
            '.jpeg': self._parse_image,
            '.png': self._parse_image,
            '.tiff': self._parse_image,
            '.tif': self._parse_image,
        }
    
    def parse(self, file_path: str) -> Dict:
        """
        解析文档
        
        Returns:
            {
                'text': str,  # 提取的文本
                'metadata': dict,  # 元数据
                'tables': list,  # 表格数据
                'images': list,  # 图片路径列表
                'needs_ocr': bool  # 是否需要OCR
            }
        """
        file_path = Path(file_path)
        ext = file_path.suffix.lower()
        
        if ext not in self.supported_formats:
            raise ValueError(f"不支持的文件格式: {ext}")
        
        parser_func = self.supported_formats[ext]
        result = parser_func(str(file_path))
        
        logger.info(f"文档解析完成: {file_path.name}, 文本长度: {len(result.get('text', ''))}")
        return result
    
    def _parse_pdf(self, file_path: str) -> Dict:
        """解析PDF文件"""
        text_parts = []
        metadata = {}
        tables = []
        images = []
        needs_ocr = False
        
        try:
            with open(file_path, 'rb') as f:
                pdf_reader = PyPDF2.PdfReader(f)
                metadata['page_count'] = len(pdf_reader.pages)
                
                for page_num, page in enumerate(pdf_reader.pages):
                    try:
                        page_text = page.extract_text()
                        if page_text.strip():
                            text_parts.append(f"--- 第 {page_num + 1} 页 ---\n{page_text}\n")
                        else:
                            # 空白页面，可能需要OCR
                            needs_ocr = True
                            images.append({
                                'page': page_num + 1,
                                'type': 'pdf_page',
                                'path': file_path
                            })
                    except Exception as e:
                        logger.warning(f"PDF页面 {page_num + 1} 解析失败: {e}")
                        needs_ocr = True
                
                # 提取PDF元数据
                if pdf_reader.metadata:
                    metadata.update({
                        'title': pdf_reader.metadata.get('/Title', ''),
                        'author': pdf_reader.metadata.get('/Author', ''),
                        'subject': pdf_reader.metadata.get('/Subject', ''),
                    })
        except Exception as e:
            logger.error(f"PDF解析失败: {e}")
            # 如果文本提取失败，尝试OCR
            needs_ocr = True
            images.append({
                'page': 1,
                'type': 'pdf_page',
                'path': file_path
            })
        
        return {
            'text': '\n'.join(text_parts),
            'metadata': metadata,
            'tables': tables,
            'images': images,
            'needs_ocr': needs_ocr
        }
    
    def _parse_docx(self, file_path: str) -> Dict:
        """解析Word文档"""
        doc = DocxDocument(file_path)
        text_parts = []
        tables = []
        
        # 提取段落文本
        for para in doc.paragraphs:
            if para.text.strip():
                text_parts.append(para.text)
        
        # 提取表格
        for table in doc.tables:
            table_data = []
            for row in table.rows:
                row_data = [cell.text.strip() for cell in row.cells]
                table_data.append(row_data)
            if table_data:
                tables.append(table_data)
        
        metadata = {
            'page_count': len(doc.paragraphs) // 50 + 1,  # 估算页数
        }
        
        return {
            'text': '\n'.join(text_parts),
            'metadata': metadata,
            'tables': tables,
            'images': [],
            'needs_ocr': False
        }
    
    def _parse_xlsx(self, file_path: str) -> Dict:
        """解析Excel文件"""
        workbook = openpyxl.load_workbook(file_path, data_only=True)
        text_parts = []
        tables = []
        
        for sheet_name in workbook.sheetnames:
            sheet = workbook[sheet_name]
            text_parts.append(f"\n=== 工作表: {sheet_name} ===\n")
            
            # 提取表格数据
            table_data = []
            for row in sheet.iter_rows(values_only=True):
                row_data = [str(cell) if cell is not None else '' for cell in row]
                if any(cell.strip() for cell in row_data):
                    table_data.append(row_data)
                    text_parts.append('\t'.join(row_data))
            
            if table_data:
                tables.append({
                    'sheet': sheet_name,
                    'data': table_data
                })
        
        metadata = {
            'sheet_count': len(workbook.sheetnames),
            'sheet_names': workbook.sheetnames
        }
        
        return {
            'text': '\n'.join(text_parts),
            'metadata': metadata,
            'tables': tables,
            'images': [],
            'needs_ocr': False
        }
    
    def _parse_image(self, file_path: str) -> Dict:
        """解析图片文件"""
        # 图片需要OCR处理
        try:
            img = Image.open(file_path)
            metadata = {
                'width': img.width,
                'height': img.height,
                'format': img.format,
                'mode': img.mode
            }
        except Exception as e:
            logger.error(f"图片读取失败: {e}")
            metadata = {}
        
        return {
            'text': '',  # 文本通过OCR提取
            'metadata': metadata,
            'tables': [],
            'images': [{
                'page': 1,
                'type': 'image',
                'path': file_path
            }],
            'needs_ocr': True
        }
    
    def detect_file_type(self, file_path: str) -> str:
        """检测文件类型"""
        ext = Path(file_path).suffix.lower()
        type_map = {
            '.pdf': 'pdf',
            '.docx': 'docx',
            '.xlsx': 'xlsx',
            '.xls': 'xlsx',
            '.jpg': 'image',
            '.jpeg': 'image',
            '.png': 'image',
            '.tiff': 'image',
            '.tif': 'image',
        }
        return type_map.get(ext, 'unknown')


