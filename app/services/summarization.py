"""
文档摘要生成服务
"""
from typing import Dict, Optional
from langchain_openai import ChatOpenAI
from langchain_text_splitters import RecursiveCharacterTextSplitter
from loguru import logger

from app.config import settings


class DocumentSummarizer:
    """文档摘要生成器"""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=settings.llm_model,
            temperature=settings.temperature,
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url
        )
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap
        )
    
    def summarize(self, text: str, document_type: Optional[str] = None, 
                  max_length: int = 500) -> str:
        """
        生成文档摘要
        
        Args:
            text: 文档文本
            document_type: 文档类型
            max_length: 最大摘要长度
        
        Returns:
            摘要文本
        """
        try:
            # 如果文本较短，直接生成摘要
            if len(text) <= 3000:
                return self._generate_summary(text, document_type, max_length)
            
            # 长文档：先分块，再汇总
            chunks = self.text_splitter.split_text(text)
            
            # 为每个块生成摘要
            chunk_summaries = []
            for i, chunk in enumerate(chunks[:10]):  # 限制块数量
                chunk_summary = self._generate_chunk_summary(chunk, i + 1)
                chunk_summaries.append(chunk_summary)
            
            # 合并所有块摘要
            combined_summary = '\n'.join(chunk_summaries)
            
            # 生成最终摘要
            final_summary = self._generate_final_summary(combined_summary, document_type, max_length)
            
            logger.info(f"摘要生成完成，长度: {len(final_summary)}")
            return final_summary
        
        except Exception as e:
            logger.error(f"摘要生成失败: {e}")
            # 返回截断的文本作为回退
            return text[:max_length] + "..." if len(text) > max_length else text
    
    def _generate_summary(self, text: str, document_type: Optional[str], 
                         max_length: int) -> str:
        """生成单个摘要"""
        prompt = f"""请为以下文档生成简洁的摘要，摘要长度不超过{max_length}字。

文档类型: {document_type or '未知'}

文档内容:
{text[:8000]}  # 限制输入长度

请生成摘要，要求：
1. 突出文档的核心内容和关键信息
2. 如果是合同，包含合同双方、金额、期限等关键信息
3. 如果是发票，包含发票号码、金额、日期等
4. 语言简洁、准确
5. 摘要长度不超过{max_length}字
"""
        
        response = self.llm.invoke(prompt)
        return response.content.strip()
    
    def _generate_chunk_summary(self, chunk: str, chunk_num: int) -> str:
        """为文档块生成摘要"""
        prompt = f"""这是文档的第{chunk_num}部分，请用1-2句话概括这部分的主要内容：

{chunk[:1000]}

摘要：
"""
        
        response = self.llm.invoke(prompt)
        return f"第{chunk_num}部分: {response.content.strip()}"
    
    def _generate_final_summary(self, combined_summary: str, 
                               document_type: Optional[str], 
                               max_length: int) -> str:
        """生成最终摘要"""
        prompt = f"""以下是文档各部分的摘要，请整合成一份完整的文档摘要，长度不超过{max_length}字：

文档类型: {document_type or '未知'}

各部分摘要:
{combined_summary}

请生成完整的文档摘要：
"""
        
        response = self.llm.invoke(prompt)
        return response.content.strip()
    
    def extract_key_points(self, text: str, num_points: int = 5) -> list:
        """提取关键要点"""
        prompt = f"""请从以下文档中提取{num_points}个关键要点：

{text[:5000]}

请以列表形式返回关键要点，每个要点一行。
"""
        
        try:
            response = self.llm.invoke(prompt)
            points = [line.strip() for line in response.content.split('\n') 
                     if line.strip() and line.strip().startswith(('-', '•', '1.', '2.'))]
            return points[:num_points]
        except Exception as e:
            logger.error(f"关键要点提取失败: {e}")
            return []

