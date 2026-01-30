from .widget import LogViewerWidget
from core.plugin_base import BaseModule

class LogViewerModule(BaseModule):
    """
    日志查看器模块入口
    """
    def __init__(self):
        super().__init__()
        self.module_name = "Smart Log Viewer"

    def init_ui(self):
        return LogViewerWidget()
