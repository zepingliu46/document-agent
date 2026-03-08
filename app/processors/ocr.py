"""
OCR 模块 - 支持多种OCR引擎
"""
import os
from typing import List, Dict, Optional
from pathlib import Path
from PIL import Image
from pdf2image import convert_from_path
import numpy as np
from loguru import logger

from app.config import settings


class OCRProcessor:
    """OCR处理器"""
    
    def __init__(self):
        self.engine = settings.ocr_engine
        self._init_engine()
    
    def _init_engine(self):
        """初始化OCR引擎"""
        if self.engine == "easyocr":
            try:
                import easyocr
                self.reader = easyocr.Reader(['ch_sim', 'en'], gpu=False)
                logger.info("EasyOCR 初始化成功")
            except Exception as e:
                logger.error(f"EasyOCR 初始化失败: {e}")
                self.engine = "tesseract"
        
        if self.engine == "paddleocr":
            try:
                from paddleocr import PaddleOCR
                self.ocr = PaddleOCR(use_angle_cls=True, lang='ch')
                logger.info("PaddleOCR 初始化成功")
            except Exception as e:
                logger.error(f"PaddleOCR 初始化失败: {e}")
                self.engine = "tesseract"
        
        if self.engine == "tesseract":
            try:
                import pytesseract
                if settings.tesseract_cmd_path:
                    pytesseract.pytesseract.tesseract_cmd = settings.tesseract_cmd_path
                logger.info("Tesseract OCR 初始化成功")
            except Exception as e:
                logger.error(f"Tesseract OCR 初始化失败: {e}")
                raise
    
    def extract_text(self, image_path: str, page_num: Optional[int] = None) -> Dict:
        """
        从图片中提取文本
        
        Args:
            image_path: 图片路径或PDF路径
            page_num: 如果是PDF，指定页码
        
        Returns:
            {
                'text': str,
                'confidence': float,
                'boxes': list  # 文本框位置信息
            }
        """
        try:
            # 如果是PDF，先转换为图片
            if image_path.lower().endswith('.pdf'):
                if page_num is not None:
                    images = convert_from_path(image_path, first_page=page_num, last_page=page_num)
                    if images:
                        image = images[0]
                    else:
                        return {'text': '', 'confidence': 0.0, 'boxes': []}
                else:
                    # 处理所有页面
                    images = convert_from_path(image_path)
                    all_text = []
                    all_boxes = []
                    for img in images:
                        result = self._process_image(img)
                        all_text.append(result['text'])
                        all_boxes.extend(result['boxes'])
                    return {
                        'text': '\n'.join(all_text),
                        'confidence': sum([r.get('confidence', 0) for r in [self._process_image(img) for img in images]]) / len(images) if images else 0,
                        'boxes': all_boxes
                    }
            else:
                image = Image.open(image_path)
            
            return self._process_image(image)
        
        except Exception as e:
            logger.error(f"OCR处理失败: {e}")
            return {'text': '', 'confidence': 0.0, 'boxes': []}
    
    def _process_image(self, image: Image.Image) -> Dict:
        """处理单个图片"""
        if self.engine == "easyocr":
            return self._easyocr_process(image)
        elif self.engine == "paddleocr":
            return self._paddleocr_process(image)
        else:
            return self._tesseract_process(image)
    
    def _easyocr_process(self, image: Image.Image) -> Dict:
        """使用EasyOCR处理"""
        img_array = np.array(image)
        results = self.reader.readtext(img_array)
        
        text_parts = []
        boxes = []
        confidences = []
        
        for (bbox, text, confidence) in results:
            text_parts.append(text)
            boxes.append(bbox)
            confidences.append(confidence)
        
        return {
            'text': '\n'.join(text_parts),
            'confidence': sum(confidences) / len(confidences) if confidences else 0.0,
            'boxes': boxes
        }
    
    def _paddleocr_process(self, image: Image.Image) -> Dict:
        """使用PaddleOCR处理"""
        img_array = np.array(image)
        results = self.ocr.ocr(img_array, cls=True)
        
        text_parts = []
        boxes = []
        confidences = []
        
        if results and results[0]:
            for line in results[0]:
                if line:
                    bbox, (text, confidence) = line
                    text_parts.append(text)
                    boxes.append(bbox)
                    confidences.append(confidence)
        
        return {
            'text': '\n'.join(text_parts),
            'confidence': sum(confidences) / len(confidences) if confidences else 0.0,
            'boxes': boxes
        }
    
    def _tesseract_process(self, image: Image.Image) -> Dict:
        """使用Tesseract处理"""
        import pytesseract
        
        # 中文+英文
        text = pytesseract.image_to_string(image, lang='chi_sim+eng')
        
        # 获取详细信息
        data = pytesseract.image_to_data(image, lang='chi_sim+eng', output_type=pytesseract.Output.DICT)
        
        boxes = []
        confidences = []
        
        n_boxes = len(data['text'])
        for i in range(n_boxes):
            if int(data['conf'][i]) > 0:
                boxes.append([
                    [data['left'][i], data['top'][i]],
                    [data['left'][i] + data['width'][i], data['top'][i]],
                    [data['left'][i] + data['width'][i], data['top'][i] + data['height'][i]],
                    [data['left'][i], data['top'][i] + data['height'][i]]
                ])
                confidences.append(float(data['conf'][i]) / 100.0)
        
        return {
            'text': text,
            'confidence': sum(confidences) / len(confidences) if confidences else 0.0,
            'boxes': boxes
        }


