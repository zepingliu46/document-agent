"""
验证工具
"""
from pathlib import Path
from typing import Tuple
from app.config import settings


ALLOWED_EXTENSIONS = {'.pdf', '.docx', '.xlsx', '.xls', '.jpg', '.jpeg', '.png', '.tiff', '.tif'}


def validate_file(file_path: str, file_size: int) -> Tuple[bool, str]:
    """
    验证文件
    
    Returns:
        (is_valid, error_message)
    """
    # 检查扩展名
    ext = Path(file_path).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        return False, f"不支持的文件格式: {ext}。支持的格式: {', '.join(ALLOWED_EXTENSIONS)}"
    
    # 检查文件大小
    if file_size > settings.max_file_size:
        max_size_mb = settings.max_file_size / 1024 / 1024
        return False, f"文件大小超过限制 ({max_size_mb}MB)"
    
    return True, ""


def get_file_type(file_path: str) -> str:
    """获取文件类型"""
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

