from .widget import MonitorWidget
from core.plugin_base import BaseModule

class MonitorModule(BaseModule):
    """
    监控模块入口
    """
    def __init__(self):
        super().__init__()
        self.module_name = "Server Monitor"

    def init_ui(self):
        return MonitorWidget()
