"""
自定义异常类
"""
from typing import Optional


class DocumentProcessingError(Exception):
    """文档处理错误"""
    def __init__(self, message: str, document_id: Optional[str] = None):
        self.message = message
        self.document_id = document_id
        super().__init__(self.message)


class StorageError(Exception):
    """存储错误"""
    def __init__(self, message: str, operation: Optional[str] = None):
        self.message = message
        self.operation = operation
        super().__init__(self.message)


class ValidationError(Exception):
    """验证错误"""
    def __init__(self, message: str, field: Optional[str] = None):
        self.message = message
        self.field = field
        super().__init__(self.message)


class OCRProcessingError(Exception):
    """OCR处理错误"""
    def __init__(self, message: str, engine: Optional[str] = None):
        self.message = message
        self.engine = engine
        super().__init__(self.message)


class LLMError(Exception):
    """LLM调用错误"""
    def __init__(self, message: str, model: Optional[str] = None):
        self.message = message
        self.model = model
        super().__init__(self.message)


