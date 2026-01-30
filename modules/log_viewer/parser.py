import re

class LogParser:
    """
    日志解析器
    负责识别日志级别、高亮规则和 Java 堆栈。
    """
    
    # 预编译正则
    REGEX_LEVEL = re.compile(r'\b(INFO|DEBUG|WARN|ERROR|FATAL|TRACE)\b')
    REGEX_TIMESTAMP = re.compile(r'^\d{4}-\d{2}-\d{2}\s\d{2}:\d{2}:\d{2}')
    REGEX_STACK_TRACE = re.compile(r'^\s*(at\s+|Caused by:|org\.|com\.|java\.|javax\.)')

    @staticmethod
    def parse_line(line_bytes: bytes) -> dict:
        """
        解析单行日志
        :return: {text, level, is_stack}
        """
        try:
            text = line_bytes.decode('utf-8', errors='replace')
        except:
            text = str(line_bytes)

        level = "NORMAL"
        is_stack = False

        # 1. 识别日志级别
        match = LogParser.REGEX_LEVEL.search(text)
        if match:
            level = match.group(1)
        
        # 2. 识别堆栈 (如果行首是空白符且包含 at/Caused by)
        if LogParser.REGEX_STACK_TRACE.match(text):
            is_stack = True
            level = "STACK" # 特殊级别用于高亮

        return {
            "text": text,
            "level": level,
            "is_stack": is_stack
        }
