import re

class VariableEngine:
    """
    变量替换引擎
    处理 {{variable}} 格式的变量替换
    """
    def __init__(self, variables=None):
        self.variables = variables or {}
        # 匹配 {{key}} 的正则
        self.pattern = re.compile(r"\{\{\s*([a-zA-Z0-9_]+)\s*\}\}")

    def update_variables(self, variables):
        """更新变量字典"""
        self.variables = variables or {}

    def replace(self, text):
        """
        替换字符串中的变量
        :param text: 原始字符串
        :return: 替换后的字符串
        """
        if not text:
            return text
            
        def _replacer(match):
            key = match.group(1)
            # 查找变量，如果找不到则保留原样
            return str(self.variables.get(key, match.group(0)))
            
        return self.pattern.sub(_replacer, text)

    def replace_dict(self, data):
        """
        递归替换字典中的值
        :param data: 原始字典
        :return: 替换后的字典
        """
        if not data:
            return {}
            
        new_data = {}
        for k, v in data.items():
            if isinstance(v, str):
                new_data[k] = self.replace(v)
            elif isinstance(v, dict):
                new_data[k] = self.replace_dict(v)
            else:
                new_data[k] = v
        return new_data
