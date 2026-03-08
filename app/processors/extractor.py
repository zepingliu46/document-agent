"""
信息提取模块 - 基于模板和LLM的结构化信息提取
"""
from typing import Dict, List, Optional, Any
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field
from loguru import logger

from app.config import settings


class ExtractedFields(BaseModel):
    """提取的字段模型"""
    # 通用字段
    document_type: Optional[str] = Field(None, description="文档类型")
    title: Optional[str] = Field(None, description="文档标题")
    date: Optional[str] = Field(None, description="文档日期")
    parties: Optional[List[str]] = Field(default_factory=list, description="相关方")
    
    # 合同相关
    contract_amount: Optional[str] = Field(None, description="合同金额")
    contract_start_date: Optional[str] = Field(None, description="合同开始日期")
    contract_end_date: Optional[str] = Field(None, description="合同结束日期")
    contract_party_a: Optional[str] = Field(None, description="甲方")
    contract_party_b: Optional[str] = Field(None, description="乙方")
    
    # 发票相关
    invoice_number: Optional[str] = Field(None, description="发票号码")
    invoice_amount: Optional[str] = Field(None, description="发票金额")
    tax_amount: Optional[str] = Field(None, description="税额")
    invoice_date: Optional[str] = Field(None, description="发票日期")
    
    # 其他字段
    custom_fields: Optional[Dict[str, Any]] = Field(default_factory=dict, description="自定义字段")


class InformationExtractor:
    """信息提取器"""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=settings.llm_model,
            temperature=settings.temperature,
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url
        )
        self.parser = PydanticOutputParser(pydantic_object=ExtractedFields)
    
    def extract(self, text: str, document_type: Optional[str] = None, 
                template: Optional[Dict] = None) -> Dict:
        """
        提取结构化信息
        
        Args:
            text: 文档文本
            document_type: 文档类型（contract, invoice, report等）
            template: 自定义提取模板
        
        Returns:
            提取的字段字典
        """
        try:
            # 构建提示词
            prompt = self._build_prompt(text, document_type, template)
            
            # 调用LLM提取
            response = self.llm.invoke(prompt)
            
            # 解析输出
            extracted = self.parser.parse(response.content)
            
            # 转换为字典
            result = extracted.dict()
            
            logger.info(f"信息提取完成，提取到 {len([v for v in result.values() if v])} 个字段")
            return result
        
        except Exception as e:
            logger.error(f"信息提取失败: {e}")
            # 返回空结果
            return ExtractedFields().dict()
    
    def _build_prompt(self, text: str, document_type: Optional[str], 
                     template: Optional[Dict]) -> str:
        """构建提取提示词"""
        
        # 截取文本（避免过长）
        max_length = 8000
        if len(text) > max_length:
            text = text[:max_length] + "\n...（文本已截断）"
        
        base_prompt = f"""你是一个专业的信息提取助手。请从以下文档中提取结构化信息。

文档内容：
{text}

请仔细分析文档，提取以下信息：
1. 文档类型（如：合同、发票、报告、简历等）
2. 文档标题
3. 日期信息
4. 相关方（当事人、公司名称等）
5. 金额信息（如合同金额、发票金额等）
6. 其他重要字段

请以JSON格式返回提取的信息。如果某个字段无法提取，请设为null。
"""
        
        # 根据文档类型添加特定提示
        if document_type == "contract":
            base_prompt += """
特别注意提取合同相关信息：
- 合同金额
- 合同开始和结束日期
- 甲方和乙方信息
"""
        elif document_type == "invoice":
            base_prompt += """
特别注意提取发票相关信息：
- 发票号码
- 发票金额和税额
- 发票日期
"""
        
        # 添加自定义模板要求
        if template:
            base_prompt += f"\n自定义提取要求：\n{template}\n"
        
        # 添加输出格式说明
        format_instructions = self.parser.get_format_instructions()
        base_prompt += f"\n输出格式要求：\n{format_instructions}"
        
        return base_prompt
    
    def extract_with_regex(self, text: str, patterns: Dict[str, str]) -> Dict:
        """使用正则表达式提取信息（快速但精度较低）"""
        import re
        results = {}
        
        for field_name, pattern in patterns.items():
            matches = re.findall(pattern, text)
            if matches:
                results[field_name] = matches[0] if len(matches) == 1 else matches
        
        return results
    
    def validate_extraction(self, extracted: Dict, document_type: str) -> Dict:
        """验证提取结果的完整性"""
        validation = {
            'is_complete': True,
            'missing_fields': [],
            'confidence': 1.0
        }
        
        # 根据文档类型检查必需字段
        required_fields = {
            'contract': ['contract_amount', 'contract_party_a', 'contract_party_b'],
            'invoice': ['invoice_number', 'invoice_amount', 'invoice_date'],
        }
        
        if document_type in required_fields:
            for field in required_fields[document_type]:
                if not extracted.get(field):
                    validation['is_complete'] = False
                    validation['missing_fields'].append(field)
                    validation['confidence'] -= 0.2
        
        validation['confidence'] = max(0.0, validation['confidence'])
        
        return validation

