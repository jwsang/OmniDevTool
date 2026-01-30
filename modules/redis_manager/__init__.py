from .widget import RedisManagerWidget
try:
    from core.plugin_base import BaseModule
except ImportError:
    # Fallback for testing isolation
    class BaseModule:
        pass

class RedisManagerModule(BaseModule):
    """
    Redis Manager Module Entry Point
    """
    def __init__(self):
        super().__init__()
        self.module_name = "Redis Manager"

    def init_ui(self):
        return RedisManagerWidget()
