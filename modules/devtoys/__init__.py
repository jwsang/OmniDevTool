from .widget import DevToysWidget
from core.plugin_base import BaseModule

class DevToysModule(BaseModule):
    """
    DevToys 模块入口
    """
    def __init__(self):
        super().__init__()
        self.module_name = "DevToys"

    def init_ui(self):
        return DevToysWidget()
