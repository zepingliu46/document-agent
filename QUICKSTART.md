# 快速启动指南

## 1. 环境准备

### Python 版本要求

**推荐使用 Python 3.10 或 3.11**（最低要求：Python 3.9）

```bash
# 检查当前 Python 版本
python --version

# 如果版本低于 3.9，请升级
# 使用 Anaconda 创建新环境（推荐）
conda create -n fastapi_env python=3.10
conda activate fastapi_env
```

**版本兼容性说明**：
- Python 3.10/3.11：✅ 完全兼容，推荐使用
- Python 3.9：⚠️ 最低支持版本
- Python 3.8 及以下：❌ 不支持

### 安装 Python 依赖

```bash
pip install -r requirements.txt
```

### 安装 OCR 依赖（可选）

#### EasyOCR（推荐）
```bash
# EasyOCR 会自动下载模型，首次运行会较慢
```

#### PaddleOCR
```bash
# PaddleOCR 需要额外安装
pip install paddlepaddle
```

#### Tesseract OCR
- Windows: 下载安装 [Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki)
- Linux: `sudo apt-get install tesseract-ocr tesseract-ocr-chi-sim`
- macOS: `brew install tesseract tesseract-lang`

### 安装 PostgreSQL（可选，默认使用SQLite）

如果使用 PostgreSQL:
```bash
# 创建数据库
createdb document_db
```

## 2. 配置环境变量

创建 `.env` 文件：

```env
# API 配置（支持 OpenAI 或 DeepSeek）
OPENAI_API_KEY=your_api_key_here
OPENAI_BASE_URL=https://api.deepseek.com/v1  # DeepSeek 使用此地址
# 如果使用 OpenAI，设置为: https://api.openai.com/v1

# LLM 模型
LLM_MODEL=deepseek-chat  # DeepSeek 模型
# 如果使用 OpenAI，设置为: gpt-4-turbo-preview

# Embedding 配置（DeepSeek 不支持，需使用其他服务）
# 选项1: 使用 OpenAI Embedding
EMBEDDING_API_KEY=your_openai_key_here
EMBEDDING_BASE_URL=https://api.openai.com/v1
EMBEDDING_MODEL=text-embedding-3-large

# 数据库（可选，默认使用SQLite）
DATABASE_URL=sqlite:///./document.db

# OCR引擎选择
OCR_ENGINE=easyocr  # 或 paddleocr, tesseract
```

**注意**: 如果使用 DeepSeek，请查看 [DEEPSEEK_CONFIG.md](DEEPSEEK_CONFIG.md) 获取详细配置说明。

## 3. 初始化数据库

```bash
# 创建迁移
alembic revision --autogenerate -m "Initial migration"

# 应用迁移
alembic upgrade head
```

## 4. 启动服务

```bash
# 方式1: 使用启动脚本
python run.py

# 方式2: 直接使用 uvicorn
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

服务启动后访问：
- API文档: http://localhost:8000/docs
- 健康检查: http://localhost:8000/health

## 5. 测试上传文档

### 使用 Python

```python
import requests

# 上传文档
with open('test.pdf', 'rb') as f:
    files = {'file': f}
    response = requests.post('http://localhost:8000/api/v1/documents/upload', files=files)
    print(response.json())
```

### 使用 cURL

```bash
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -F "file=@test.pdf"
```

## 6. 查询文档

```python
import requests

# 查询文档内容
response = requests.post('http://localhost:8000/api/v1/query', json={
    "question": "文档的主要内容是什么？",
    "top_k": 5
})
print(response.json())
```

## 常见问题

### 1. OCR 初始化失败

**问题**: EasyOCR/PaddleOCR 初始化失败

**解决**: 
- 确保网络连接正常（首次运行需要下载模型）
- 或切换到 Tesseract OCR
- 检查系统依赖是否安装完整

### 2. 数据库连接失败

**问题**: PostgreSQL 连接失败

**解决**:
- 检查数据库服务是否启动
- 验证 DATABASE_URL 配置
- 或使用 SQLite（修改 DATABASE_URL 为 `sqlite:///./document.db`）

### 3. OpenAI API 调用失败

**问题**: LLM 调用失败

**解决**:
- 检查 OPENAI_API_KEY 是否正确
- 检查网络连接
- 验证 API 额度

### 4. 文件上传失败

**问题**: 文件大小超限

**解决**:
- 检查文件大小是否超过 MAX_FILE_SIZE 限制
- 或修改配置增加限制

## 性能优化建议

1. **使用 GPU**: 如果使用 EasyOCR 或 PaddleOCR，GPU 可以显著提升 OCR 速度
2. **批量处理**: 对于大量文档，考虑实现批量上传接口
3. **缓存**: 添加 Redis 缓存常用查询结果
4. **异步处理**: 文档处理已经是异步的，但可以进一步优化

## 下一步

- 查看 [ARCHITECTURE.md](ARCHITECTURE.md) 了解系统架构
- 查看 [examples/](examples/) 目录了解更多使用示例
- 根据需要自定义提取模板和分类规则

