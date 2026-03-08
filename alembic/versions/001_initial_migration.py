"""Initial migration: create document tables

Revision ID: 001_initial
Revises: 
Create Date: 2024-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
import json

# revision identifiers, used by Alembic.
revision = '001_initial'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 创建 documents 表（MySQL 兼容：所有 String 字段指定长度）
    op.create_table(
        'documents',
        sa.Column('id', sa.String(36), nullable=False),  # UUID 固定36字符
        sa.Column('filename', sa.String(255), nullable=False),  # 文件名最长255字符
        sa.Column('file_path', sa.String(500), nullable=False),  # 文件路径
        sa.Column('file_type', sa.String(50), nullable=False),  # pdf, docx, xlsx, image
        sa.Column('file_size', sa.Integer(), nullable=False),
        sa.Column('status', sa.String(20), server_default='pending', nullable=True),  # pending, processing, completed, failed
        sa.Column('processing_error', sa.Text(), nullable=True),
        sa.Column('document_type', sa.String(50), nullable=True),  # contract, invoice, report, resume
        sa.Column('category', sa.String(100), nullable=True),
        sa.Column('summary', sa.Text(), nullable=True),
        sa.Column('extracted_fields', sa.JSON(), nullable=True),
        sa.Column('page_count', sa.Integer(), server_default='0', nullable=True),
        sa.Column('language', sa.String(10), server_default='zh', nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.Column('is_vectorized', sa.Boolean(), server_default='false', nullable=True),
        sa.Column('vector_ids', sa.JSON(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_documents_filename'), 'documents', ['filename'], unique=False)
    
    # 创建 document_chunks 表
    op.create_table(
        'document_chunks',
        sa.Column('id', sa.String(36), nullable=False),  # UUID 固定36字符
        sa.Column('document_id', sa.String(36), nullable=False),  # 关联 documents.id
        sa.Column('chunk_index', sa.Integer(), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('chunk_metadata', sa.JSON(), nullable=True),
        sa.Column('vector_id', sa.String(100), nullable=True),  # 向量ID
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_document_chunks_document_id'), 'document_chunks', ['document_id'], unique=False)
    op.create_index(op.f('ix_document_chunks_vector_id'), 'document_chunks', ['vector_id'], unique=False)
    
    # 创建 query_history 表
    op.create_table(
        'query_history',
        sa.Column('id', sa.String(36), nullable=False),  # UUID 固定36字符
        sa.Column('question', sa.Text(), nullable=False),
        sa.Column('answer', sa.Text(), nullable=True),
        sa.Column('document_ids', sa.JSON(), nullable=True),
        sa.Column('confidence', sa.Float(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )


def downgrade() -> None:
    op.drop_table('query_history')
    op.drop_index(op.f('ix_document_chunks_vector_id'), table_name='document_chunks')
    op.drop_index(op.f('ix_document_chunks_document_id'), table_name='document_chunks')
    op.drop_table('document_chunks')
    op.drop_index(op.f('ix_documents_filename'), table_name='documents')
    op.drop_table('documents')

