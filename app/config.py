"""
配置管理模块
"""
from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    """应用配置"""
    
    # API Keys（支持 OpenAI 和 DeepSeek）
    openai_api_key: str = ""
    openai_base_url: str = "https://api.deepseek.com/v1"  # DeepSeek API 地址
    # 如果使用 OpenAI，设置为: https://api.openai.com/v1
    
    # 数据库配置（默认使用SQLite）
    database_url: str = "sqlite:///./document.db"
    redis_url: str = "redis://localhost:6379/0"
    
    # 向量数据库
    chroma_persist_dir: str = "./chroma_db"
    
    # OCR 配置
    ocr_engine: str = "easyocr"  # easyocr, paddleocr, tesseract
    tesseract_cmd_path: Optional[str] = None
    
    # 文件存储
    upload_dir: str = "./uploads"
    processed_dir: str = "./processed"
    max_file_size: int = 104857600  # 100MB
    
    # 服务配置
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    workers: int = 4
    
    # 日志级别
    log_level: str = "INFO"
    
    # LLM 配置
    llm_model: str = "deepseek-chat"  # DeepSeek 模型，如果使用 OpenAI 改为: gpt-4-turbo-preview
    embedding_model: str = "text-embedding-3-large"  # DeepSeek 不支持 embedding，需使用 OpenAI 或其他服务
    embedding_api_key: Optional[str] = None  # 如果 embedding_model 需要不同的 API key
    embedding_base_url: Optional[str] = None  # 如果 embedding_model 需要不同的 base_url
    temperature: float = 0.1
    
    # 文档处理配置
    chunk_size: int = 1000
    chunk_overlap: int = 200
    max_document_pages: int = 500
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# 创建全局配置实例
settings = Settings()

# 确保目录存在
os.makedirs(settings.upload_dir, exist_ok=True)
os.makedirs(settings.processed_dir, exist_ok=True)
os.makedirs(settings.chroma_persist_dir, exist_ok=True)

