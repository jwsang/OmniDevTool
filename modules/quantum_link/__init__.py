from .widget import QuantumLinkWidget
from core.plugin_base import BaseModule

class QuantumLinkModule(BaseModule):
    """
    QuantumLink - 高级 API 调试模块
    """
    def __init__(self):
        super().__init__()
        self.module_name = "QuantumLink"

    def init_ui(self):
        return QuantumLinkWidget()
