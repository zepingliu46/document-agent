# 数据库设置指南

## 数据库初始化

### 方法 1: 使用初始化脚本（推荐）

```bash
python init_db.py
```

这个脚本会：
- 自动创建所有数据库表
- 显示创建的表列表
- 处理错误并给出提示

### 方法 2: 使用 Alembic 迁移

```bash
# 1. 创建迁移（如果还没有）
alembic revision --autogenerate -m "Initial migration: create document tables"

# 2. 应用迁移
alembic upgrade head
```

### 方法 3: 直接使用 SQLAlchemy（开发环境）

```python
from app.models.document import Base
from app.config import settings
from sqlalchemy import create_engine

engine = create_engine(settings.database_url)
Base.metadata.create_all(engine)
```

## 数据库表结构

### 1. documents 表（文档主表）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | String | 主键，UUID |
| filename | String | 文件名 |
| file_path | String | 文件路径 |
| file_type | String | 文件类型（pdf, docx, xlsx, image） |
| file_size | Integer | 文件大小（字节） |
| status | String | 处理状态（pending, processing, completed, failed） |
| processing_error | Text | 处理错误信息 |
| document_type | String | 文档类型（contract, invoice, report等） |
| category | String | 文档类别 |
| summary | Text | 文档摘要 |
| extracted_fields | JSON | 提取的结构化字段 |
| page_count | Integer | 页数 |
| language | String | 语言（默认：zh） |
| created_at | DateTime | 创建时间 |
| updated_at | DateTime | 更新时间 |
| is_vectorized | Boolean | 是否已向量化 |
| vector_ids | JSON | 向量ID列表 |

### 2. document_chunks 表（文档分块表）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | String | 主键，UUID |
| document_id | String | 文档ID（外键） |
| chunk_index | Integer | 分块索引 |
| content | Text | 分块内容 |
| chunk_metadata | JSON | 分块元数据 |
| vector_id | String | 向量ID |
| created_at | DateTime | 创建时间 |

### 3. query_history 表（查询历史表）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | String | 主键，UUID |
| question | Text | 查询问题 |
| answer | Text | 回答 |
| document_ids | JSON | 相关文档ID列表 |
| confidence | Float | 置信度 |
| created_at | DateTime | 创建时间 |

## 数据库配置

### SQLite（默认，开发环境）

```env
DATABASE_URL=sqlite:///./document.db
```

### PostgreSQL（生产环境）

```env
DATABASE_URL=postgresql://user:password@localhost:5432/document_db
```

### MySQL（可选）

```env
DATABASE_URL=mysql+pymysql://user:password@localhost:3306/document_db
```

## 验证数据库

```python
from app.models.document import Document, DocumentChunk, QueryHistory
from app.config import settings
from sqlalchemy import create_engine, inspect

engine = create_engine(settings.database_url)
inspector = inspect(engine)

# 检查表是否存在
tables = inspector.get_table_names()
print("数据库表：", tables)

# 应该看到：['documents', 'document_chunks', 'query_history']
```

## 常见问题

### Q: 表已存在错误

**A**: 如果表已存在，可以：
1. 删除旧表后重新创建（开发环境）
2. 使用 Alembic 迁移管理（生产环境）

### Q: 数据库连接失败

**A**: 检查：
1. 数据库服务是否启动
2. DATABASE_URL 配置是否正确
3. 数据库用户权限是否足够

### Q: JSON 字段不支持（SQLite）

**A**: SQLite 3.9+ 支持 JSON，如果版本过低，SQLAlchemy 会自动处理为 TEXT 类型。

## 下一步

数据库初始化完成后，可以：
1. 启动服务：`python run.py`
2. 上传文档测试
3. 查看数据库中的记录


