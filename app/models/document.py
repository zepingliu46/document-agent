"""
文档数据模型
"""
from sqlalchemy import Column, String, Integer, DateTime, Text, JSON, Boolean, Float
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
import uuid

Base = declarative_base()


class Document(Base):
    """文档表"""
    __tablename__ = "documents"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))  # UUID 固定36字符
    filename = Column(String(255), nullable=False, index=True)  # 文件名最长255字符
    file_path = Column(String(500), nullable=False)  # 文件路径
    file_type = Column(String(50), nullable=False)  # pdf, docx, xlsx, image
    file_size = Column(Integer, nullable=False)
    
    # 处理状态
    status = Column(String(20), default="pending")  # pending, processing, completed, failed
    processing_error = Column(Text, nullable=True)
    
    # 提取的信息
    document_type = Column(String(50), nullable=True)  # contract, invoice, report, resume
    category = Column(String(100), nullable=True)
    summary = Column(Text, nullable=True)
    extracted_fields = Column(JSON, nullable=True)  # 结构化字段
    
    # 元数据
    page_count = Column(Integer, default=0)
    language = Column(String(10), default="zh")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 向量化状态
    is_vectorized = Column(Boolean, default=False)
    vector_ids = Column(JSON, nullable=True)  # 存储向量ID列表


class DocumentChunk(Base):
    """文档分块表"""
    __tablename__ = "document_chunks"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))  # UUID 固定36字符
    document_id = Column(String(36), nullable=False, index=True)  # 关联 documents.id
    chunk_index = Column(Integer, nullable=False)
    content = Column(Text, nullable=False)
    chunk_metadata = Column(JSON, nullable=True)  # 页码、位置等信息（metadata 是 SQLAlchemy 保留字）
    vector_id = Column(String(100), nullable=True, index=True)  # 向量ID
    created_at = Column(DateTime, default=datetime.utcnow)


class QueryHistory(Base):
    """查询历史表"""
    __tablename__ = "query_history"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))  # UUID 固定36字符
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=True)
    document_ids = Column(JSON, nullable=True)  # 相关文档ID列表
    confidence = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

