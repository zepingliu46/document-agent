# 安装指南

## 依赖冲突解决方案

### 问题说明

`paddleocr 2.7.0.3` 要求 `opencv-python<=4.6.0.66`，因此我们已将 `opencv-python` 版本固定为 `4.6.0.66`。

### 安装步骤

#### 1. 创建虚拟环境（推荐）

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

#### 2. 升级 pip

```bash
python -m pip install --upgrade pip
```

#### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 已修复的依赖问题

1. **opencv-python**: 已调整为 `4.6.0.66` 以兼容 `paddleocr 2.7.0.3`
2. **camelot-py**: 已移除，因为 `pdftopng>=0.2.3` 依赖不可用（代码中未使用）

### LangChain 依赖冲突解决

如果遇到 `langsmith` 版本冲突，尝试以下方案：

**方案1（推荐）**: 使用更新的版本范围
```bash
pip install langgraph>=0.2.0 langchain>=0.2.0 langchain-community>=0.2.0 langsmith>=0.1.0,<0.2.0
```

**方案2**: 使用兼容版本文件
```bash
pip install -r requirements-compatible.txt
```

**方案3**: 手动安装兼容版本
```bash
pip install langgraph==0.2.28 langchain==0.2.16 langchain-community==0.2.16 langsmith==0.1.129
pip install -r requirements.txt
```

### 如果遇到其他依赖冲突

#### 方案1: 分步安装（推荐）

如果遇到依赖冲突，可以分步安装：

```bash
# 1. 先安装核心框架
pip install fastapi uvicorn[standard] pydantic pydantic-settings

# 2. 安装 LangGraph 和 LangChain
pip install langgraph==0.0.20 langchain==0.1.0 langchain-openai==0.0.2 langchain-community==0.0.10

# 3. 安装文档处理库
pip install pypdf2 python-docx openpyxl Pillow pdf2image pytesseract

# 4. 安装 OCR（注意顺序：先安装 opencv-python）
pip install opencv-python==4.6.0.66
pip install easyocr==1.7.0
pip install paddleocr==2.7.0.3

# 5. 安装其他依赖（camelot-py 已移除，因为依赖问题）
pip install -r requirements.txt
```

#### 方案2: 使用 conda（如果 pip 无法解决）

```bash
# 创建 conda 环境
conda create -n document_processor python=3.10
conda activate document_processor

# 安装 opencv（conda 版本通常更稳定）
conda install opencv=4.6.0 -c conda-forge

# 然后安装其他依赖
pip install -r requirements.txt
```

#### 方案3: 移除版本限制（不推荐）

如果仍有问题，可以尝试移除部分包的版本限制，让 pip 自动解决：

```bash
# 编辑 requirements.txt，将某些包的 == 改为 >=
# 例如：opencv-python>=4.6.0,<=4.6.0.66
```

### 可选依赖

某些功能是可选的，如果不需要可以跳过：

#### 如果不需要 PaddleOCR

```bash
# 注释掉 requirements.txt 中的 paddleocr 行
# paddleocr==2.7.0.3

# 然后可以安装更新版本的 opencv-python
pip install opencv-python>=4.8.0
```

#### 如果不需要 EasyOCR

```bash
# 注释掉 requirements.txt 中的 easyocr 行
# easyocr==1.7.0
```

#### 如果不需要 PostgreSQL

```bash
# 注释掉 requirements.txt 中的 psycopg2-binary 行
# psycopg2-binary==2.9.9

# 系统将使用 SQLite（默认）
```

#### 如果 tabula-py 也有问题

```bash
# 注释掉 requirements.txt 中的 tabula-py 行
# tabula-py==2.9.0

# 表格提取功能将使用文本解析方式（已实现）
```

### 验证安装

```bash
# 测试导入
python -c "import fastapi, langgraph, cv2; print('核心依赖安装成功')"
python -c "import easyocr; print('EasyOCR 安装成功')"
python -c "import paddleocr; print('PaddleOCR 安装成功')"
```

### 常见问题

#### Q: opencv-python 安装失败

**A**: 尝试使用预编译的 wheel 文件：
```bash
pip install opencv-python==4.6.0.66 --only-binary :all:
```

#### Q: paddleocr 安装很慢

**A**: paddleocr 首次安装需要下载模型，请确保网络连接正常。可以使用国内镜像：
```bash
pip install paddleocr==2.7.0.3 -i https://pypi.tuna.tsinghua.edu.cn/simple
```

#### Q: 某些包找不到匹配的版本

**A**: 可能是 Python 版本不兼容。建议使用 Python 3.9-3.11：
```bash
python --version  # 检查版本
```

#### Q: PyMuPDF 构建失败

**A**: PyMuPDF 从源码构建需要 C++ 编译工具。解决方案：

**方案1（推荐）**: 使用预编译的 wheel：
```bash
pip install --only-binary :all: PyMuPDF
```

**方案2**: 如果方案1失败，先单独安装 PyMuPDF：
```bash
pip install PyMuPDF --prefer-binary
```

**方案3**: 如果仍有问题，可以暂时跳过 pdf2image（OCR 功能会受影响）：
```bash
# 注释掉 requirements.txt 中的 pdf2image
# pdf2image==1.16.3
# 然后手动安装其他依赖
```

### 最小化安装（仅核心功能）

如果只需要核心功能，可以只安装必要的包：

```bash
pip install fastapi uvicorn pydantic pydantic-settings
pip install langgraph langchain langchain-openai
pip install pypdf2 python-docx openpyxl Pillow
pip install openai tiktoken
pip install sqlalchemy chromadb
```

这样安装后，OCR 功能将不可用，但其他功能正常。

