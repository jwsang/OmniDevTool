from .widget import DatabaseWidget
from core.plugin_base import BaseModule

class DatabaseModule(BaseModule):
    """
    数据库模块入口
    """
    def __init__(self):
        super().__init__()
        self.module_name = "SQL Manager"

    def init_ui(self):
        return DatabaseWidget()
