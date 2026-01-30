from .widget import RelaxWidget
from core.plugin_base import BaseModule

class RelaxModule(BaseModule):
    """
    摸鱼模块
    """
    def __init__(self):
        super().__init__()
        self.module_name = "Relax"

    def init_ui(self):
        return RelaxWidget()
