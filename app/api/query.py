"""
查询 API
"""
from fastapi import APIRouter, HTTPException
from loguru import logger

from app.schemas.document import DocumentQuery, DocumentQueryResponse
from app.services.storage import StorageService
from app.services.qa import QAService

router = APIRouter(prefix="/api/v1/query", tags=["query"])

# 初始化服务
storage_service = StorageService()
qa_service = QAService(storage_service)


@router.post("", response_model=DocumentQueryResponse)
async def query_documents(query: DocumentQuery):
    """
    查询文档内容
    """
    try:
        result = qa_service.answer(
            question=query.question,
            document_ids=query.document_ids,
            top_k=query.top_k
        )
        
        return DocumentQueryResponse(
            answer=result['answer'],
            sources=result['sources'],
            confidence=result['confidence'],
            document_ids=result['document_ids']
        )
    
    except Exception as e:
        logger.error(f"查询失败: {e}")
        raise HTTPException(status_code=500, detail=f"查询失败: {str(e)}")


