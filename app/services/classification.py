"""
文档分类服务
"""
from typing import Dict, List, Optional
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from loguru import logger

from app.config import settings


class DocumentClassifier:
    """文档分类器"""
    
    # 预定义类别
    CATEGORIES = {
        'contract': '合同',
        'invoice': '发票',
        'report': '报告',
        'resume': '简历',
        'certificate': '证书',
        'statement': '对账单',
        'agreement': '协议',
        'proposal': '提案',
        'other': '其他'
    }
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=settings.llm_model,
            temperature=0.1,  # 分类任务使用较低温度
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url
        )
    
    def classify(self, text: str, filename: Optional[str] = None) -> Dict:
        """
        分类文档
        
        Returns:
            {
                'category': str,  # 类别代码
                'category_name': str,  # 类别名称
                'confidence': float,  # 置信度
                'subcategory': Optional[str]  # 子类别
            }
        """
        try:
            # 截取文本用于分类
            text_sample = text[:2000] if len(text) > 2000 else text
            
            prompt = f"""请对以下文档进行分类。

文档文件名: {filename or '未知'}
文档内容（前2000字符）:
{text_sample}

可选类别：
{self._format_categories()}

请返回文档的类别代码（如 contract, invoice 等），并说明分类理由。
如果文档不属于任何预定义类别，返回 'other'。

请以JSON格式返回：
{{
    "category": "类别代码",
    "category_name": "类别名称",
    "confidence": 0.0-1.0之间的置信度,
    "reason": "分类理由"
}}
"""
            
            response = self.llm.invoke(prompt)
            
            # 解析响应（简单实现，实际可以使用更严格的解析）
            import json
            import re
            json_match = re.search(r'\{[^}]+\}', response.content, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
            else:
                # 回退到关键词匹配
                result = self._keyword_classify(text, filename)
            
            # 验证类别
            if result.get('category') not in self.CATEGORIES:
                result['category'] = 'other'
                result['category_name'] = self.CATEGORIES['other']
            
            logger.info(f"文档分类完成: {result.get('category')}, 置信度: {result.get('confidence', 0)}")
            return result
        
        except Exception as e:
            logger.error(f"文档分类失败: {e}")
            # 回退到关键词分类
            return self._keyword_classify(text, filename)
    
    def _format_categories(self) -> str:
        """格式化类别列表"""
        return '\n'.join([f"- {code}: {name}" for code, name in self.CATEGORIES.items()])
    
    def _keyword_classify(self, text: str, filename: Optional[str] = None) -> Dict:
        """基于关键词的简单分类（回退方案）"""
        text_lower = text.lower()
        filename_lower = (filename or '').lower()
        combined = text_lower + ' ' + filename_lower
        
        # 关键词匹配
        keywords = {
            'contract': ['合同', 'contract', '协议', 'agreement'],
            'invoice': ['发票', 'invoice', '账单', 'bill'],
            'report': ['报告', 'report', '总结', 'summary'],
            'resume': ['简历', 'resume', 'cv', '履历'],
            'certificate': ['证书', 'certificate', '证明', '证明书'],
            'statement': ['对账单', 'statement', '明细', '清单'],
        }
        
        scores = {}
        for category, words in keywords.items():
            score = sum([1 for word in words if word in combined])
            if score > 0:
                scores[category] = score
        
        if scores:
            category = max(scores, key=scores.get)
            confidence = min(0.9, scores[category] / 3.0)
        else:
            category = 'other'
            confidence = 0.5
        
        return {
            'category': category,
            'category_name': self.CATEGORIES.get(category, '其他'),
            'confidence': confidence,
            'reason': '基于关键词匹配'
        }

