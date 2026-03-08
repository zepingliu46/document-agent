# 使用示例

## Python 示例

```python
import requests

# 1. 上传文档
with open('contract.pdf', 'rb') as f:
    files = {'file': f}
    response = requests.post('http://localhost:8000/api/v1/documents/upload', files=files)
    document_id = response.json()['document_id']

# 2. 查询文档状态
response = requests.get(f'http://localhost:8000/api/v1/documents/{document_id}/status')
print(response.json())

# 3. 获取文档信息
response = requests.get(f'http://localhost:8000/api/v1/documents/{document_id}')
print(response.json())

# 4. 查询文档内容
response = requests.post('http://localhost:8000/api/v1/query', json={
    "question": "去年与A公司的合同金额是多少？",
    "top_k": 5
})
print(response.json())
```

## cURL 示例

### 上传文档
```bash
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@contract.pdf"
```

### 查询文档
```bash
curl -X POST "http://localhost:8000/api/v1/query" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "去年与A公司的合同金额是多少？",
    "top_k": 5
  }'
```


