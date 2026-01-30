import requests
import time
from PySide6.QtCore import QObject, Signal, QRunnable, Slot

class RequestSignals(QObject):
    """
    定义请求相关的信号
    """
    finished = Signal(object) # 返回 Response 对象
    error = Signal(str)
    started = Signal()

class RequestWorker(QRunnable):
    """
    异步请求执行器
    """
    def __init__(self, method, url, headers=None, params=None, data=None, json=None):
        super().__init__()
        self.method = method
        self.url = url
        self.headers = headers
        self.params = params
        self.data = data
        self.json = json
        self.signals = RequestSignals()

    @Slot()
    def run(self):
        self.signals.started.emit()
        try:
            start_time = time.time()
            # 发送请求
            response = requests.request(
                method=self.method,
                url=self.url,
                headers=self.headers,
                params=self.params,
                data=self.data,
                json=self.json,
                timeout=30 # 默认超时 30秒
            )
            # 计算耗时 (毫秒)
            response.elapsed_ms = (time.time() - start_time) * 1000
            self.signals.finished.emit(response)
        except Exception as e:
            self.signals.error.emit(str(e))
