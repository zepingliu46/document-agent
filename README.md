# 多智能体智能文档处理中心

基于 LangGraph 的企业级智能文档处理系统，支持多格式文档的自动解析、信息提取、分类归档、摘要生成和智能问答。

## ✨ 功能特性

- 📄 **多格式支持**: PDF、Word、Excel、图片、扫描件
- 🔍 **智能解析**: OCR、布局分析、表格识别
- 📊 **信息提取**: 基于模板的结构化字段提取
- 🏷️ **自动分类**: 文档类型自动识别和归档
- 📝 **摘要生成**: 自动生成文档摘要
- 💬 **智能问答**: 基于文档内容的自然语言问答
- 🗄️ **数据入库**: 向量数据库 + 关系数据库双重存储
- 🔄 **工作流编排**: LangGraph 多智能体协作处理
- 🎨 **Web界面**: 美观的前端界面，支持拖拽上传

## 🏗️ 系统架构

```
文档上传 → 格式检测 → 解析/OCR → 布局分析 → 信息提取 → 分类 → 摘要 → 向量化 → 入库 → 问答服务
```

## 🚀 快速开始

### 1. 环境要求

- Python 3.10 或 3.11（推荐）
- 8GB+ 内存（推荐）

### 2. 安装依赖

```bash
# 克隆项目
git clone <your-repo-url>
cd fastapi

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 3. 配置环境变量

创建 `.env` 文件：

```env
# DeepSeek API 配置（推荐，成本低）
OPENAI_API_KEY=sk-your-deepseek-key
OPENAI_BASE_URL=https://api.deepseek.com/v1
LLM_MODEL=deepseek-chat

# Embedding 配置（DeepSeek 不支持，需使用其他服务）
EMBEDDING_API_KEY=sk-your-openai-key
EMBEDDING_BASE_URL=https://api.openai.com/v1
EMBEDDING_MODEL=text-embedding-3-large

# 数据库配置（默认使用 SQLite）
DATABASE_URL=sqlite:///./document.db

# OCR 配置
OCR_ENGINE=easyocr
```

### 4. 初始化数据库

```bash
python init_db.py
```

### 5. 启动服务

```bash
python run.py
```

访问 http://localhost:8000 使用 Web 界面

## 📖 使用文档

- [快速开始指南](QUICKSTART.md)
- [完整使用手册](USER_GUIDE.md)
- [前端使用指南](FRONTEND_GUIDE.md)
- [数据库设置](DATABASE_SETUP.md)
- [DeepSeek 配置](DEEPSEEK_CONFIG.md)
- [系统架构](ARCHITECTURE.md)
- [故障排除](TROUBLESHOOTING.md)

## 🎯 使用示例

### Web 界面

启动服务后访问 http://localhost:8000，使用图形界面：
- 拖拽上传文档
- 查看文档列表和状态
- 智能问答

### API 调用

```python
import requests

# 上传文档
with open('contract.pdf', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/api/v1/documents/upload',
        files={'file': f}
    )
    doc_id = response.json()['document_id']

# 查询文档
response = requests.post(
    'http://localhost:8000/api/v1/query',
    json={"question": "合同金额是多少？"}
)
print(response.json()['answer'])
```

## 📁 项目结构

```
fastapi/
├── app/                    # 应用代码
│   ├── agents/            # LangGraph 工作流
│   ├── api/               # API 路由
│   ├── models/            # 数据模型
│   ├── processors/        # 文档处理
│   ├── services/          # 业务服务
│   └── utils/             # 工具函数
├── static/                # 前端界面
│   └── index.html
├── alembic/              # 数据库迁移
├── examples/             # 使用示例
├── requirements.txt      # 依赖列表
├── init_db.py           # 数据库初始化
└── run.py               # 启动脚本
```

## 🛠️ 技术栈

- **后端**: FastAPI, LangGraph, LangChain
- **前端**: HTML5, Bootstrap 5, JavaScript
- **文档处理**: PyPDF2, python-docx, EasyOCR, PaddleOCR
- **数据库**: SQLite/PostgreSQL/MySQL, ChromaDB
- **LLM**: DeepSeek / OpenAI

## 📝 API 文档

启动服务后访问: http://localhost:8000/docs

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

## 🙏 致谢

- LangGraph 团队
- LangChain 社区
- 所有贡献者
