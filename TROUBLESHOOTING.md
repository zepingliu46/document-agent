# 故障排除指南

## ModuleNotFoundError: No module named 'exceptions'

### 问题原因

这个错误通常由以下原因引起：

1. **依赖库版本不兼容**：某些旧版本的库（如 chromadb）可能引用了不存在的 `exceptions` 模块
2. **缺少自定义异常模块**：项目需要自定义异常类但模块未创建

### 解决方案

#### 方案 1: 更新依赖版本（推荐）

```bash
# 更新 chromadb 到最新版本
pip install --upgrade chromadb>=0.4.22
```

#### 方案 2: 已创建 exceptions 模块

项目已包含 `app/utils/exceptions.py`，包含以下异常类：
- `DocumentProcessingError` - 文档处理错误
- `StorageError` - 存储错误
- `ValidationError` - 验证错误
- `OCRProcessingError` - OCR处理错误
- `LLMError` - LLM调用错误

#### 方案 3: 检查导入

如果错误仍然存在，检查是否有代码直接导入 `exceptions`：

```python
# 错误的导入
from exceptions import SomeError

# 正确的导入
from app.utils.exceptions import SomeError
```

### 验证修复

```bash
# 重新安装依赖
pip install -r requirements.txt

# 测试导入
python -c "from app.utils.exceptions import DocumentProcessingError; print('OK')"
```

## 其他常见问题

### 1. SQLAlchemy metadata 保留字错误

**错误**: `Attribute name 'metadata' is reserved`

**解决**: 已修复，`DocumentChunk.metadata` 已重命名为 `chunk_metadata`

### 2. LangChain text_splitter 导入错误

**错误**: `No module named 'langchain.text_splitter'`

**解决**: 已修复，使用 `langchain_text_splitters` 包

### 3. PyMuPDF 构建失败

**错误**: `Failed to build PyMuPDF`

**解决**: 使用预编译版本：
```bash
pip install --only-binary :all: PyMuPDF
```

### 4. opencv-python 版本冲突

**错误**: `opencv-python` 与 `paddleocr` 版本冲突

**解决**: 已修复，使用 `opencv-python==4.6.0.66`

## 获取帮助

如果问题仍未解决，请提供：
1. 完整的错误堆栈跟踪
2. Python 版本：`python --version`
3. 已安装的包版本：`pip list | grep -E "chromadb|langchain|sqlalchemy"`


