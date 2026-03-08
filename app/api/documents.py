"""
文档管理 API
"""
import os
import uuid
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from typing import List
from loguru import logger

from app.config import settings
from app.schemas.document import DocumentUploadResponse, DocumentInfo, ProcessingStatus
from app.services.storage import StorageService
from app.agents.document_workflow import DocumentWorkflow
from app.utils.validators import validate_file

router = APIRouter(prefix="/api/v1/documents", tags=["documents"])

# 初始化服务
storage_service = StorageService()
workflow = DocumentWorkflow(storage_service)


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...)
):
    """
    上传文档并开始处理
    """
    try:
        # 读取文件内容
        file_content = await file.read()
        
        # 验证文件
        is_valid, error_msg = validate_file(file.filename, len(file_content))
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_msg)
        
        # 生成文档ID
        document_id = str(uuid.uuid4())
        
        # 保存文件
        file_ext = Path(file.filename).suffix
        saved_filename = f"{document_id}{file_ext}"
        file_path = os.path.join(settings.upload_dir, saved_filename)
        
        with open(file_path, "wb") as f:
            f.write(file_content)
        
        # 创建文档记录
        document_data = {
            'id': document_id,
            'filename': file.filename,
            'file_path': file_path,
            'file_type': file_ext[1:] if file_ext else 'unknown',
            'file_size': len(file_content),
            'status': 'pending'
        }
        
        doc_id = storage_service.save_document(document_data)
        
        # 后台处理文档
        background_tasks.add_task(
            process_document_task,
            document_id=doc_id,
            file_path=file_path,
            filename=file.filename
        )
        
        logger.info(f"文档上传成功: {file.filename}, ID: {doc_id}")
        
        return DocumentUploadResponse(
            document_id=doc_id,
            filename=file.filename,
            file_type=file_ext[1:] if file_ext else 'unknown',
            status='pending',
            message='文档已上传，正在处理中'
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"文档上传失败: {e}")
        raise HTTPException(status_code=500, detail=f"上传失败: {str(e)}")


def process_document_task(document_id: str, file_path: str, filename: str):
    """后台处理文档任务"""
    try:
        logger.info(f"开始处理文档: {filename}")
        
        # 执行工作流
        final_state = workflow.process(document_id, file_path, filename)
        
        if final_state.get('status') == 'failed':
            logger.error(f"文档处理失败: {filename}, 错误: {final_state.get('error')}")
            storage_service.update_document(document_id, {
                'status': 'failed',
                'processing_error': final_state.get('error', '未知错误')
            })
        else:
            logger.info(f"文档处理成功: {filename}")
    
    except Exception as e:
        logger.error(f"文档处理任务失败: {e}")
        storage_service.update_document(document_id, {
            'status': 'failed',
            'processing_error': str(e)
        })


@router.get("/", response_model=List[DocumentInfo])
async def list_documents(skip: int = 0, limit: int = 100):
    """获取文档列表"""
    try:
        db = storage_service.SessionLocal()
        try:
            from app.models.document import Document
            documents = db.query(Document).offset(skip).limit(limit).all()
            return [
                DocumentInfo(
                    id=doc.id,
                    filename=doc.filename,
                    file_type=doc.file_type,
                    file_size=doc.file_size,
                    status=doc.status,
                    document_type=doc.document_type,
                    category=doc.category,
                    summary=doc.summary,
                    extracted_fields=doc.extracted_fields,
                    page_count=doc.page_count,
                    language=doc.language,
                    created_at=doc.created_at,
                    updated_at=doc.updated_at
                )
                for doc in documents
            ]
        finally:
            db.close()
    except Exception as e:
        logger.error(f"获取文档列表失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取列表失败: {str(e)}")


@router.get("/{document_id}", response_model=DocumentInfo)
async def get_document(document_id: str):
    """获取文档信息"""
    doc = storage_service.get_document(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")
    
    return DocumentInfo(
        id=doc.id,
        filename=doc.filename,
        file_type=doc.file_type,
        file_size=doc.file_size,
        status=doc.status,
        document_type=doc.document_type,
        category=doc.category,
        summary=doc.summary,
        extracted_fields=doc.extracted_fields,
        page_count=doc.page_count,
        language=doc.language,
        created_at=doc.created_at,
        updated_at=doc.updated_at
    )


@router.get("/{document_id}/status", response_model=ProcessingStatus)
async def get_processing_status(document_id: str):
    """获取处理状态"""
    doc = storage_service.get_document(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")
    
    return ProcessingStatus(
        document_id=doc.id,
        status=doc.status,
        error=doc.processing_error
    )


@router.delete("/{document_id}")
async def delete_document(document_id: str):
    """删除文档"""
    doc = storage_service.get_document(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")
    
    try:
        # 删除文件
        if os.path.exists(doc.file_path):
            os.remove(doc.file_path)
        
        # 删除数据库记录和向量
        storage_service.delete_document(document_id)
        
        return {"message": "文档已删除"}
    
    except Exception as e:
        logger.error(f"删除文档失败: {e}")
        raise HTTPException(status_code=500, detail=f"删除失败: {str(e)}")
