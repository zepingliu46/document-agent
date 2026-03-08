# DeepSeek API 配置指南

## 快速配置

### 1. 创建 `.env` 文件

在项目根目录创建 `.env` 文件，添加以下配置：

```env
# DeepSeek API 配置
OPENAI_API_KEY=sk-your-deepseek-api-key-here
OPENAI_BASE_URL=https://api.deepseek.com/v1

# LLM 模型（DeepSeek）
LLM_MODEL=deepseek-chat

# Embedding 配置（DeepSeek 不支持 embedding，需使用其他服务）
# 选项1: 使用 OpenAI 的 embedding（需要 OpenAI API Key）
EMBEDDING_API_KEY=sk-your-openai-api-key-here
EMBEDDING_BASE_URL=https://api.openai.com/v1
EMBEDDING_MODEL=text-embedding-3-large

# 选项2: 使用其他 embedding 服务（如智谱AI、百度等）
# 需要修改 app/services/storage.py 中的嵌入模型初始化代码
```

### 2. DeepSeek 模型说明

DeepSeek 支持的模型：
- `deepseek-chat`: 对话模型（推荐）
- `deepseek-coder`: 代码专用模型

### 3. Embedding 服务选择

**重要**: DeepSeek 目前不支持 embedding API，您需要：

#### 选项 A: 使用 OpenAI Embedding（推荐）

```env
# LLM 使用 DeepSeek
OPENAI_API_KEY=sk-deepseek-key
OPENAI_BASE_URL=https://api.deepseek.com/v1
LLM_MODEL=deepseek-chat

# Embedding 使用 OpenAI
EMBEDDING_API_KEY=sk-openai-key
EMBEDDING_BASE_URL=https://api.openai.com/v1
EMBEDDING_MODEL=text-embedding-3-large
```

#### 选项 B: 使用其他 Embedding 服务

可以修改 `app/services/storage.py` 使用其他 embedding 服务，例如：

- **智谱AI**: 使用 `langchain_zhipu` 
- **百度**: 使用 `langchain_baidu_qianfan`
- **本地模型**: 使用 `sentence-transformers`

### 4. 验证配置

启动服务后，检查日志确认配置正确：

```bash
python run.py
```

查看日志中是否有 API 调用错误。

## 配置示例

### 完整配置示例（DeepSeek + OpenAI Embedding）

```env
# DeepSeek 配置
OPENAI_API_KEY=sk-your-deepseek-key
OPENAI_BASE_URL=https://api.deepseek.com/v1
LLM_MODEL=deepseek-chat

# OpenAI Embedding 配置
EMBEDDING_API_KEY=sk-your-openai-key
EMBEDDING_BASE_URL=https://api.openai.com/v1
EMBEDDING_MODEL=text-embedding-3-large

# 其他配置
DATABASE_URL=sqlite:///./document.db
OCR_ENGINE=easyocr
```

### 仅使用 DeepSeek（无 Embedding，功能受限）

如果暂时不需要向量搜索功能，可以：

```env
OPENAI_API_KEY=sk-your-deepseek-key
OPENAI_BASE_URL=https://api.deepseek.com/v1
LLM_MODEL=deepseek-chat
```

注意：这样配置后，文档上传和问答功能中的向量搜索将不可用，但其他功能（解析、分类、摘要等）正常。

## 常见问题

### Q: DeepSeek API 调用失败

**A**: 检查以下几点：
1. API Key 是否正确
2. Base URL 是否为 `https://api.deepseek.com/v1`
3. 账户余额是否充足
4. 网络连接是否正常

### Q: Embedding 功能不可用

**A**: DeepSeek 不支持 embedding，需要：
1. 配置独立的 embedding API（如 OpenAI）
2. 或使用其他 embedding 服务
3. 或暂时禁用向量搜索功能

### Q: 如何切换回 OpenAI？

**A**: 修改 `.env` 文件：

```env
OPENAI_API_KEY=sk-your-openai-key
OPENAI_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-4-turbo-preview
EMBEDDING_MODEL=text-embedding-3-large
```

## 成本优化建议

1. **LLM 使用 DeepSeek**：成本更低
2. **Embedding 使用 OpenAI**：质量更高，但成本也更高
3. **或使用本地 Embedding 模型**：完全免费，但需要更多资源

## 技术支持

- DeepSeek 官方文档: https://platform.deepseek.com/
- DeepSeek API 文档: https://platform.deepseek.com/api-docs/


