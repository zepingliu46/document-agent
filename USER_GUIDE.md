# 使用指南

## 📖 目录

1. [快速开始](#快速开始)
2. [配置说明](#配置说明)
3. [启动服务](#启动服务)
4. [API 使用](#api-使用)
5. [使用场景示例](#使用场景示例)
6. [常见问题](#常见问题)

---

## 快速开始

### 1. 环境准备

**Python 版本要求**：Python 3.10 或 3.11（推荐）

```bash
# 检查 Python 版本
python --version

# 如果版本不对，创建新环境（Anaconda）
conda create -n fastapi_env python=3.10
conda activate fastapi_env
```

### 2. 安装依赖

```bash
# 进入项目目录
cd D:\yanjiu\fastapi

# 安装依赖
pip install -r requirements.txt
```

### 3. 配置环境变量

创建 `.env` 文件：

```env
# DeepSeek API 配置（LLM 使用）
OPENAI_API_KEY=sk-your-deepseek-api-key
OPENAI_BASE_URL=https://api.deepseek.com/v1
LLM_MODEL=deepseek-chat

# Embedding 配置（DeepSeek 不支持，需使用其他服务）
# 选项1: 使用 OpenAI Embedding
EMBEDDING_API_KEY=sk-your-openai-key
EMBEDDING_BASE_URL=https://api.openai.com/v1
EMBEDDING_MODEL=text-embedding-3-large

# 数据库配置（默认使用 SQLite）
DATABASE_URL=sqlite:///./document.db
# 或使用 MySQL
# DATABASE_URL=mysql+pymysql://user:password@localhost:3306/document_db

# OCR 配置
OCR_ENGINE=easyocr  # 或 paddleocr, tesseract

# 其他配置
LOG_LEVEL=INFO
```

### 4. 初始化数据库

```bash
# 方法1: 使用初始化脚本
python init_db.py

# 方法2: 使用 Alembic
alembic upgrade head
```

### 5. 启动服务

```bash
# 方法1: 使用启动脚本
python run.py

# 方法2: 直接使用 uvicorn
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

服务启动后，访问：
- **API 文档**: http://localhost:8000/docs
- **健康检查**: http://localhost:8000/health

---

## 配置说明

### API Key 配置

#### 使用 DeepSeek（推荐，成本低）

```env
OPENAI_API_KEY=sk-your-deepseek-key
OPENAI_BASE_URL=https://api.deepseek.com/v1
LLM_MODEL=deepseek-chat
```

#### 使用 OpenAI

```env
OPENAI_API_KEY=sk-your-openai-key
OPENAI_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-4-turbo-preview
```

### Embedding 配置

**重要**：DeepSeek 不支持 embedding，需要单独配置：

```env
# 使用 OpenAI Embedding
EMBEDDING_API_KEY=sk-your-openai-key
EMBEDDING_BASE_URL=https://api.openai.com/v1
EMBEDDING_MODEL=text-embedding-3-large
```

### 数据库配置

#### SQLite（开发环境，默认）

```env
DATABASE_URL=sqlite:///./document.db
```

#### MySQL（生产环境）

```env
DATABASE_URL=mysql+pymysql://user:password@localhost:3306/document_db
```

#### PostgreSQL（生产环境）

```env
DATABASE_URL=postgresql://user:password@localhost:5432/document_db
```

### OCR 配置

```env
# EasyOCR（推荐，支持中英文）
OCR_ENGINE=easyocr

# PaddleOCR（中文优化）
OCR_ENGINE=paddleocr

# Tesseract（需要系统安装）
OCR_ENGINE=tesseract
TESSERACT_CMD_PATH=C:/Program Files/Tesseract-OCR/tesseract.exe
```

---

## 启动服务

### 开发模式（带热重载）

```bash
python run.py
```

### 生产模式

```bash
# 使用 Gunicorn + Uvicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### 验证服务

访问 http://localhost:8000/health，应该返回：

```json
{
  "status": "healthy"
}
```

---

## API 使用

### 1. 上传文档

#### Python 示例

```python
import requests

# 上传文档
with open('contract.pdf', 'rb') as f:
    files = {'file': f}
    response = requests.post(
        'http://localhost:8000/api/v1/documents/upload',
        files=files
    )
    result = response.json()
    print(result)
    # {
    #   "document_id": "xxx-xxx-xxx",
    #   "filename": "contract.pdf",
    #   "file_type": "pdf",
    #   "status": "pending",
    #   "message": "文档已上传，正在处理中"
    # }
    document_id = result['document_id']
```

#### cURL 示例

```bash
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -H "accept: application/json" \
  -F "file=@contract.pdf"
```

### 2. 查询文档处理状态

```python
import requests
import time

document_id = "your-document-id"

# 查询状态
while True:
    response = requests.get(
        f'http://localhost:8000/api/v1/documents/{document_id}/status'
    )
    status = response.json()
    print(f"状态: {status['status']}")
    
    if status['status'] in ['completed', 'failed']:
        break
    
    time.sleep(2)  # 等待2秒后再次查询
```

### 3. 获取文档信息

```python
import requests

document_id = "your-document-id"

response = requests.get(
    f'http://localhost:8000/api/v1/documents/{document_id}'
)
doc_info = response.json()

print(f"文档类型: {doc_info['document_type']}")
print(f"类别: {doc_info['category']}")
print(f"摘要: {doc_info['summary']}")
print(f"提取的字段: {doc_info['extracted_fields']}")
```

### 4. 查询文档内容（智能问答）

```python
import requests

# 查询文档内容
response = requests.post(
    'http://localhost:8000/api/v1/query',
    json={
        "question": "去年与A公司的合同金额是多少？",
        "top_k": 5
    }
)

result = response.json()
print(f"答案: {result['answer']}")
print(f"置信度: {result['confidence']}")
print(f"来源文档: {result['document_ids']}")
```

### 5. 限定文档范围查询

```python
import requests

# 只在特定文档中查询
response = requests.post(
    'http://localhost:8000/api/v1/query',
    json={
        "question": "合同的有效期是多久？",
        "document_ids": ["doc-id-1", "doc-id-2"],  # 限定文档范围
        "top_k": 3
    }
)
```

### 6. 删除文档

```python
import requests

document_id = "your-document-id"

response = requests.delete(
    f'http://localhost:8000/api/v1/documents/{document_id}'
)
print(response.json())  # {"message": "文档已删除"}
```

---

## 使用场景示例

### 场景1: 合同管理

```python
import requests
import time

# 1. 上传合同
with open('contract_2024.pdf', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/api/v1/documents/upload',
        files={'file': f}
    )
    doc_id = response.json()['document_id']

# 2. 等待处理完成
while True:
    status = requests.get(
        f'http://localhost:8000/api/v1/documents/{doc_id}/status'
    ).json()
    if status['status'] == 'completed':
        break
    time.sleep(2)

# 3. 获取合同信息
doc_info = requests.get(
    f'http://localhost:8000/api/v1/documents/{doc_id}'
).json()

print(f"合同金额: {doc_info['extracted_fields'].get('contract_amount')}")
print(f"甲方: {doc_info['extracted_fields'].get('contract_party_a')}")
print(f"乙方: {doc_info['extracted_fields'].get('contract_party_b')}")

# 4. 查询合同内容
query = requests.post(
    'http://localhost:8000/api/v1/query',
    json={"question": "合同的付款方式是什么？"}
).json()
print(f"答案: {query['answer']}")
```

### 场景2: 批量文档处理

```python
import requests
import os
from pathlib import Path

# 批量上传文档
documents_dir = Path('./documents')
document_ids = []

for file_path in documents_dir.glob('*.pdf'):
    with open(file_path, 'rb') as f:
        response = requests.post(
            'http://localhost:8000/api/v1/documents/upload',
            files={'file': f}
        )
        doc_id = response.json()['document_id']
        document_ids.append(doc_id)
        print(f"已上传: {file_path.name}, ID: {doc_id}")

print(f"共上传 {len(document_ids)} 个文档")
```

### 场景3: 文档检索和问答

```python
import requests

# 查询所有相关文档
response = requests.post(
    'http://localhost:8000/api/v1/query',
    json={
        "question": "2024年所有合同的总额是多少？",
        "top_k": 10
    }
)

result = response.json()
print(f"答案: {result['answer']}")
print(f"相关文档数量: {len(result['document_ids'])}")
print(f"置信度: {result['confidence']}")

# 查看来源
for source in result['sources']:
    print(f"- 文档 {source['document_id']}: {source['content'][:100]}...")
```

---

## 完整工作流程

### 文档处理流程

```
1. 上传文档
   ↓
2. 自动解析（PDF/Word/Excel/图片）
   ↓
3. OCR识别（如果需要）
   ↓
4. 布局分析
   ↓
5. 文档分类
   ↓
6. 信息提取
   ↓
7. 摘要生成
   ↓
8. 向量化存储
   ↓
9. 完成，可用于查询
```

### 典型使用流程

```python
# 步骤1: 上传文档
upload_response = requests.post(
    'http://localhost:8000/api/v1/documents/upload',
    files={'file': open('document.pdf', 'rb')}
)
document_id = upload_response.json()['document_id']

# 步骤2: 等待处理（可选，也可以异步处理）
# 系统会自动在后台处理文档

# 步骤3: 查询文档信息
doc_info = requests.get(
    f'http://localhost:8000/api/v1/documents/{document_id}'
).json()

# 步骤4: 使用问答功能
answer = requests.post(
    'http://localhost:8000/api/v1/query',
    json={"question": "文档的主要内容是什么？"}
).json()
```

---

## 常见问题

### Q1: 文档上传后一直显示 "pending" 状态

**A**: 检查：
1. 后台任务是否正常运行
2. 查看日志文件 `logs/app_*.log`
3. 检查 API Key 是否正确配置

### Q2: OCR 处理很慢

**A**: 
1. 首次使用 EasyOCR 需要下载模型，会较慢
2. 如果使用 GPU，可以加速处理
3. 大文件建议分批处理

### Q3: 查询返回 "未找到相关文档"

**A**: 
1. 检查文档是否已处理完成（status=completed）
2. 检查文档是否已向量化（is_vectorized=true）
3. 确认 Embedding API 配置正确

### Q4: 如何查看处理进度？

**A**: 
```python
response = requests.get(
    f'http://localhost:8000/api/v1/documents/{document_id}/status'
)
print(response.json())
```

### Q5: 支持哪些文件格式？

**A**: 
- PDF (.pdf)
- Word (.docx)
- Excel (.xlsx, .xls)
- 图片 (.jpg, .jpeg, .png, .tiff, .tif)

### Q6: 如何批量处理文档？

**A**: 可以循环调用上传接口，系统会自动在后台处理每个文档。

---

## 交互式 API 文档

启动服务后，访问 **http://localhost:8000/docs** 可以查看：
- 所有 API 接口
- 请求/响应示例
- 在线测试功能

---

## 更多帮助

- **项目文档**: 查看 `README.md`
- **架构说明**: 查看 `ARCHITECTURE.md`
- **故障排除**: 查看 `TROUBLESHOOTING.md`
- **数据库设置**: 查看 `DATABASE_SETUP.md`

---

## 快速参考

### 主要 API 端点

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/v1/documents/upload` | 上传文档 |
| GET | `/api/v1/documents/{id}` | 获取文档信息 |
| GET | `/api/v1/documents/{id}/status` | 获取处理状态 |
| DELETE | `/api/v1/documents/{id}` | 删除文档 |
| POST | `/api/v1/query` | 查询文档内容 |

### 状态码说明

- `pending`: 等待处理
- `processing`: 正在处理
- `completed`: 处理完成
- `failed`: 处理失败

---

祝您使用愉快！如有问题，请查看日志文件或相关文档。


