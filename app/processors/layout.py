"""
布局分析模块 - 识别文档结构（标题、段落、表格、图片等）
"""
from typing import Dict, List, Tuple
import re
from loguru import logger


class LayoutAnalyzer:
    """布局分析器"""
    
    def __init__(self):
        # 标题模式
        self.title_patterns = [
            r'^第[一二三四五六七八九十\d]+[章节条]',  # 第X章
            r'^\d+[\.、]\s*.+',  # 1. 标题
            r'^[（(]\d+[）)]\s*.+',  # (1) 标题
            r'^[一二三四五六七八九十]+[、．]\s*.+',  # 一、标题
        ]
        
        # 表格识别模式
        self.table_pattern = r'\|.+\|'
    
    def analyze(self, text: str, metadata: Dict = None) -> Dict:
        """
        分析文档布局
        
        Returns:
            {
                'sections': list,  # 章节列表
                'tables': list,  # 表格位置
                'headers': list,  # 标题列表
                'paragraphs': list,  # 段落列表
            }
        """
        lines = text.split('\n')
        
        sections = []
        headers = []
        paragraphs = []
        current_section = None
        
        for i, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue
            
            # 检测标题
            if self._is_title(line):
                headers.append({
                    'text': line,
                    'level': self._get_title_level(line),
                    'line_number': i
                })
                
                # 开始新章节
                if current_section:
                    sections.append(current_section)
                
                current_section = {
                    'title': line,
                    'content': [],
                    'start_line': i
                }
            
            # 检测表格
            elif self._is_table_line(line):
                if current_section:
                    current_section['content'].append({
                        'type': 'table_row',
                        'text': line,
                        'line_number': i
                    })
                else:
                    paragraphs.append({
                        'type': 'table_row',
                        'text': line,
                        'line_number': i
                    })
            
            # 普通段落
            else:
                if current_section:
                    current_section['content'].append({
                        'type': 'paragraph',
                        'text': line,
                        'line_number': i
                    })
                else:
                    paragraphs.append({
                        'type': 'paragraph',
                        'text': line,
                        'line_number': i
                    })
        
        # 添加最后一个章节
        if current_section:
            sections.append(current_section)
        
        # 识别表格
        tables = self._extract_tables(text)
        
        return {
            'sections': sections,
            'tables': tables,
            'headers': headers,
            'paragraphs': paragraphs,
            'total_lines': len(lines)
        }
    
    def _is_title(self, line: str) -> bool:
        """判断是否为标题"""
        for pattern in self.title_patterns:
            if re.match(pattern, line):
                return True
        return False
    
    def _get_title_level(self, line: str) -> int:
        """获取标题级别"""
        if re.match(r'^第[一二三四五六七八九十\d]+章', line):
            return 1
        elif re.match(r'^\d+[\.、]', line):
            return 2
        elif re.match(r'^[（(]\d+[）)]', line):
            return 3
        elif re.match(r'^[一二三四五六七八九十]+[、．]', line):
            return 2
        return 1
    
    def _is_table_line(self, line: str) -> bool:
        """判断是否为表格行"""
        # 简单的表格检测：包含多个分隔符
        if '|' in line or '\t' in line:
            parts = re.split(r'[|\t]+', line)
            if len(parts) >= 3:
                return True
        return False
    
    def _extract_tables(self, text: str) -> List[Dict]:
        """提取表格"""
        tables = []
        lines = text.split('\n')
        
        current_table = None
        for i, line in enumerate(lines):
            if self._is_table_line(line):
                if current_table is None:
                    current_table = {
                        'start_line': i,
                        'rows': []
                    }
                current_table['rows'].append(line)
            else:
                if current_table and len(current_table['rows']) >= 2:
                    tables.append(current_table)
                current_table = None
        
        if current_table and len(current_table['rows']) >= 2:
            tables.append(current_table)
        
        return tables
    
    def extract_key_regions(self, text: str, layout: Dict) -> Dict:
        """提取关键区域（如合同的关键条款）"""
        key_regions = {
            'parties': [],  # 当事人
            'dates': [],  # 日期
            'amounts': [],  # 金额
            'signatures': []  # 签名区域
        }
        
        # 提取日期
        date_pattern = r'\d{4}年\d{1,2}月\d{1,2}日|\d{4}-\d{2}-\d{2}|\d{4}/\d{2}/\d{2}'
        dates = re.findall(date_pattern, text)
        key_regions['dates'] = dates
        
        # 提取金额
        amount_pattern = r'[¥$€]\s*\d+[.,]?\d*[万千百十]?|人民币\s*\d+[.,]?\d*[万千百十]?'
        amounts = re.findall(amount_pattern, text)
        key_regions['amounts'] = amounts
        
        # 提取当事人（简单模式）
        party_patterns = [
            r'甲方[：:]\s*([^\n]+)',
            r'乙方[：:]\s*([^\n]+)',
            r'委托方[：:]\s*([^\n]+)',
            r'受托方[：:]\s*([^\n]+)',
        ]
        for pattern in party_patterns:
            matches = re.findall(pattern, text)
            key_regions['parties'].extend(matches)
        
        return key_regions


