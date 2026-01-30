from PySide6.QtWidgets import QWidget
from abc import ABC, abstractmethod
from typing import Dict, Any

class BaseModule(ABC):
    """
    模块基类 (接口)
    所有功能模块 (如 Terminal, Monitor) 都必须继承此类。
    """
    
    def __init__(self):
        self.module_name = "BaseModule"

    @abstractmethod
    def init_ui(self) -> QWidget:
        """
        初始化模块的 UI 界面
        :return: 返回该模块的主 Widget，用于添加到主窗口的 Tab 中
        """
        pass

    def get_config(self) -> Dict[str, Any]:
        """
        获取模块的配置信息
        """
        return {}

    def load_config(self, config: Dict[str, Any]):
        """
        加载配置信息
        """
        pass

    def on_close(self):
        """
        模块关闭时的清理操作 (如断开连接)
        """
        pass
