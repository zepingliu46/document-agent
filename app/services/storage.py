"""
存储服务 - 向量数据库和关系数据库
"""
from typing import List, Dict, Optional, Any
import chromadb
from chromadb.config import Settings as ChromaSettings
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from loguru import logger

from app.config import settings
from app.models.document import Base, Document, DocumentChunk, QueryHistory


class StorageService:
    """存储服务"""
    
    def __init__(self):
        # 初始化关系数据库
        self.engine = create_engine(settings.database_url)
        Base.metadata.create_all(self.engine)
        self.SessionLocal = sessionmaker(bind=self.engine)
        
        # 初始化向量数据库
        self.chroma_client = chromadb.PersistentClient(
            path=settings.chroma_persist_dir,
            settings=ChromaSettings(anonymized_telemetry=False)
        )
        
        # 初始化嵌入模型
        # 如果配置了独立的 embedding API，使用独立配置；否则使用默认配置
        embedding_key = settings.embedding_api_key or settings.openai_api_key
        embedding_url = settings.embedding_base_url or settings.openai_base_url
        
        self.embeddings = OpenAIEmbeddings(
            model=settings.embedding_model,
            openai_api_key=embedding_key,
            openai_api_base=embedding_url
        )
        
        # 文本分割器
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap
        )
        
        # 获取或创建集合
        self.collection = self.chroma_client.get_or_create_collection(
            name="documents",
            metadata={"hnsw:space": "cosine"}
        )
    
    def save_document(self, document_data: Dict) -> str:
        """保存文档到关系数据库"""
        db = self.SessionLocal()
        try:
            doc = Document(**document_data)
            db.add(doc)
            db.commit()
            db.refresh(doc)
            return doc.id
        except Exception as e:
            db.rollback()
            logger.error(f"保存文档失败: {e}")
            raise
        finally:
            db.close()
    
    def vectorize_document(self, document_id: str, text: str, 
                          metadata: Optional[Dict] = None) -> List[str]:
        """将文档向量化并存入向量数据库"""
        try:
            # 分割文本
            chunks = self.text_splitter.split_text(text)
            
            # 生成嵌入
            embeddings_list = self.embeddings.embed_documents(chunks)
            
            # 准备数据
            ids = [f"{document_id}_chunk_{i}" for i in range(len(chunks))]
            metadatas = [
                {
                    'document_id': document_id,
                    'chunk_index': i,
                    'text_length': len(chunk),
                    **(metadata or {})
                }
                for i, chunk in enumerate(chunks)
            ]
            
            # 存入向量数据库
            self.collection.add(
                ids=ids,
                embeddings=embeddings_list,
                documents=chunks,
                metadatas=metadatas
            )
            
            # 保存分块信息到关系数据库
            db = self.SessionLocal()
            try:
                for i, chunk in enumerate(chunks):
                    chunk_obj = DocumentChunk(
                        document_id=document_id,
                        chunk_index=i,
                        content=chunk,
                        chunk_metadata=metadatas[i],  # 使用 chunk_metadata 而不是 metadata（保留字）
                        vector_id=ids[i]
                    )
                    db.add(chunk_obj)
                db.commit()
            except Exception as e:
                db.rollback()
                logger.error(f"保存分块信息失败: {e}")
            finally:
                db.close()
            
            logger.info(f"文档向量化完成: {document_id}, 分块数: {len(chunks)}")
            return ids
        
        except Exception as e:
            logger.error(f"文档向量化失败: {e}")
            raise
    
    def search_similar(self, query: str, top_k: int = 5, 
                      document_ids: Optional[List[str]] = None) -> List[Dict]:
        """相似度搜索"""
        try:
            # 生成查询嵌入
            query_embedding = self.embeddings.embed_query(query)
            
            # 构建过滤条件
            where = {}
            if document_ids:
                where['document_id'] = {'$in': document_ids}
            
            # 搜索
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                where=where if where else None
            )
            
            # 格式化结果
            similar_docs = []
            if results['ids'] and len(results['ids'][0]) > 0:
                for i in range(len(results['ids'][0])):
                    similar_docs.append({
                        'chunk_id': results['ids'][0][i],
                        'content': results['documents'][0][i],
                        'metadata': results['metadatas'][0][i],
                        'distance': results['distances'][0][i] if 'distances' in results else None
                    })
            
            return similar_docs
        
        except Exception as e:
            logger.error(f"相似度搜索失败: {e}")
            return []
    
    def get_document(self, document_id: str) -> Optional[Document]:
        """获取文档"""
        db = self.SessionLocal()
        try:
            return db.query(Document).filter(Document.id == document_id).first()
        finally:
            db.close()
    
    def update_document(self, document_id: str, updates: Dict):
        """更新文档"""
        db = self.SessionLocal()
        try:
            doc = db.query(Document).filter(Document.id == document_id).first()
            if doc:
                for key, value in updates.items():
                    setattr(doc, key, value)
                db.commit()
        except Exception as e:
            db.rollback()
            logger.error(f"更新文档失败: {e}")
            raise
        finally:
            db.close()
    
    def save_query_history(self, question: str, answer: str, 
                          document_ids: List[str], confidence: Optional[float] = None):
        """保存查询历史"""
        db = self.SessionLocal()
        try:
            history = QueryHistory(
                question=question,
                answer=answer,
                document_ids=document_ids,
                confidence=confidence
            )
            db.add(history)
            db.commit()
        except Exception as e:
            db.rollback()
            logger.error(f"保存查询历史失败: {e}")
        finally:
            db.close()
    
    def delete_document(self, document_id: str):
        """删除文档及其向量"""
        db = self.SessionLocal()
        try:
            # 删除向量
            chunks = db.query(DocumentChunk).filter(
                DocumentChunk.document_id == document_id
            ).all()
            chunk_ids = [chunk.vector_id for chunk in chunks if chunk.vector_id]
            if chunk_ids:
                self.collection.delete(ids=chunk_ids)
            
            # 删除关系数据库记录
            db.query(DocumentChunk).filter(
                DocumentChunk.document_id == document_id
            ).delete()
            db.query(Document).filter(Document.id == document_id).delete()
            db.commit()
        except Exception as e:
            db.rollback()
            logger.error(f"删除文档失败: {e}")
            raise
        finally:
            db.close()

