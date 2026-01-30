from PySide6.QtCore import QObject, Signal

class EventBus(QObject):
    """
    事件总线
    用于模块之间的解耦通信。所有模块都可以通过这个单例发送和接收信号。
    """
    
    # 定义通用信号
    
    # 日志相关信号
    # 参数: (source_name: str, log_line: str)
    # 例如: source_name="app.log", log_line="[ERROR] NullPointerException..."
    log_line_received = Signal(str, str)
    
    # 状态栏消息信号
    # 参数: (message: str, duration_ms: int)
    status_message = Signal(str, int)
    
    # 模块切换信号
    # 参数: (module_name: str)
    switch_module = Signal(str)

    # 服务器状态变更信号 (用于监控模块)
    # 参数: (host: str, cpu_percent: float, mem_percent: float)
    server_status_changed = Signal(str, float, float)

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(EventBus, cls).__new__(cls)
        return cls._instance

# 全局单例
event_bus = EventBus()
