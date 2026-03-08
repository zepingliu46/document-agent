"""
文档相关的 Pydantic 模式
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime


class DocumentUploadResponse(BaseModel):
    """文档上传响应"""
    document_id: str
    filename: str
    file_type: str
    status: str
    message: str


class DocumentInfo(BaseModel):
    """文档信息"""
    id: str
    filename: str
    file_type: str
    file_size: int
    status: str
    document_type: Optional[str] = None
    category: Optional[str] = None
    summary: Optional[str] = None
    extracted_fields: Optional[Dict[str, Any]] = None
    page_count: int = 0
    language: str = "zh"
    created_at: datetime
    updated_at: datetime


class DocumentQuery(BaseModel):
    """文档查询请求"""
    question: str = Field(..., description="查询问题")
    document_ids: Optional[List[str]] = Field(None, description="限定查询的文档ID列表")
    top_k: int = Field(5, description="返回的相关文档数量")


class DocumentQueryResponse(BaseModel):
    """文档查询响应"""
    answer: str
    sources: List[Dict[str, Any]] = Field(default_factory=list)
    confidence: Optional[float] = None
    document_ids: List[str] = Field(default_factory=list)


class ProcessingStatus(BaseModel):
    """处理状态"""
    document_id: str
    status: str
    progress: Optional[float] = None
    current_step: Optional[str] = None
    error: Optional[str] = None


