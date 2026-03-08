"""
使用示例
"""
import requests
import json

# API 基础URL
BASE_URL = "http://localhost:8000"


def upload_document(file_path: str):
    """上传文档"""
    print(f"上传文档: {file_path}")
    
    with open(file_path, 'rb') as f:
        files = {'file': f}
        response = requests.post(f"{BASE_URL}/api/v1/documents/upload", files=files)
    
    result = response.json()
    print(f"上传结果: {json.dumps(result, indent=2, ensure_ascii=False)}")
    return result.get('document_id')


def get_document_status(document_id: str):
    """获取文档处理状态"""
    response = requests.get(f"{BASE_URL}/api/v1/documents/{document_id}/status")
    result = response.json()
    print(f"处理状态: {json.dumps(result, indent=2, ensure_ascii=False)}")
    return result


def get_document_info(document_id: str):
    """获取文档信息"""
    response = requests.get(f"{BASE_URL}/api/v1/documents/{document_id}")
    result = response.json()
    print(f"文档信息: {json.dumps(result, indent=2, ensure_ascii=False)}")
    return result


def query_documents(question: str, document_ids: list = None):
    """查询文档"""
    print(f"查询问题: {question}")
    
    data = {
        "question": question,
        "top_k": 5
    }
    if document_ids:
        data["document_ids"] = document_ids
    
    response = requests.post(f"{BASE_URL}/api/v1/query", json=data)
    result = response.json()
    print(f"查询结果: {json.dumps(result, indent=2, ensure_ascii=False)}")
    return result


if __name__ == "__main__":
    # 示例1: 上传文档
    # document_id = upload_document("path/to/your/document.pdf")
    
    # 示例2: 查询文档状态
    # get_document_status(document_id)
    
    # 示例3: 获取文档信息
    # get_document_info(document_id)
    
    # 示例4: 查询文档内容
    # query_documents("去年与A公司的合同金额是多少？")
    
    print("请取消注释上面的示例代码来运行")


