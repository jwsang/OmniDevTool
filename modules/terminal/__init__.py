from .widget import TerminalWidget
from core.plugin_base import BaseModule

class TerminalModule(BaseModule):
    """
    终端模块入口
    """
    def __init__(self):
        super().__init__()
        self.module_name = "SSH Terminal"

    def init_ui(self):
        return TerminalWidget()
