from PySide6.QtCore import QRunnable, QThreadPool, QObject, Signal
import traceback
import sys

class WorkerSignals(QObject):
    """
    定义工作线程的信号
    """
    finished = Signal()
    error = Signal(tuple)
    result = Signal(object)
    progress = Signal(int)

class Worker(QRunnable):
    """
    通用工作线程类
    封装具体的任务函数，在 QThreadPool 中运行。
    """
    def __init__(self, fn, *args, **kwargs):
        super(Worker, self).__init__()
        self.fn = fn
        self.args = args
        self.kwargs = kwargs
        self.signals = WorkerSignals()

    def run(self):
        """
        执行任务的主逻辑
        """
        try:
            result = self.fn(*self.args, **self.kwargs)
        except:
            traceback.print_exc()
            exctype, value = sys.exc_info()[:2]
            self.signals.error.emit((exctype, value, traceback.format_exc()))
        else:
            self.signals.result.emit(result)
        finally:
            self.signals.finished.emit()

class AsyncHelper:
    """
    异步任务助手
    简化在后台线程执行任务的操作。
    """
    def __init__(self):
        self.thread_pool = QThreadPool.globalInstance()

    def run_async(self, func, on_result=None, on_error=None, *args, **kwargs):
        """
        异步运行函数
        :param func: 要运行的耗时函数
        :param on_result: 成功时的回调函数 (可选)
        :param on_error: 失败时的回调函数 (可选)
        """
        worker = Worker(func, *args, **kwargs)
        if on_result:
            worker.signals.result.connect(on_result)
        if on_error:
            worker.signals.error.connect(on_error)
        
        self.thread_pool.start(worker)

# 全局单例
async_helper = AsyncHelper()
