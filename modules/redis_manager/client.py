from PySide6.QtCore import QObject, Signal, QRunnable, Slot, QThreadPool
import redis

class RedisWorkerSignals(QObject):
    finished = Signal(object)
    error = Signal(str)

class RedisWorker(QRunnable):
    def __init__(self, func, *args, **kwargs):
        super().__init__()
        self.func = func
        self.args = args
        self.kwargs = kwargs
        self.signals = RedisWorkerSignals()

    @Slot()
    def run(self):
        try:
            result = self.func(*self.args, **self.kwargs)
            self.signals.finished.emit(result)
        except Exception as e:
            self.signals.error.emit(str(e))

class RedisClient(QObject):
    def __init__(self):
        super().__init__()
        self.pool = QThreadPool.globalInstance()
        self.connection = None

    def connect(self, host, port, password=None, username=None, db=0):
        try:
            self.connection = redis.Redis(
                host=host,
                port=int(port),
                password=password,
                username=username,
                db=db,
                decode_responses=True,
                socket_timeout=5
            )
            self.connection.ping()
            return True
        except Exception as e:
            raise e

    def execute_async(self, func_name, *args, callback=None, error_callback=None):
        if not self.connection:
            if error_callback:
                error_callback("Not connected")
            return

        func = getattr(self.connection, func_name)
        worker = RedisWorker(func, *args)
        
        if callback:
            worker.signals.finished.connect(callback)
        if error_callback:
            worker.signals.error.connect(error_callback)
            
        self.pool.start(worker)

    def scan_keys(self, pattern="*", count=1000):
        # Synchronous scan for simplicity in tree building, 
        # but in production might want async.
        # Here we just wrap scan_iter
        keys = []
        try:
            # Limit to prevent freezing on huge DBs
            for key in self.connection.scan_iter(match=pattern, count=count):
                keys.append(key)
                if len(keys) >= 10000: # Hard limit for GUI
                    break
        except Exception as e:
            print(f"Scan error: {e}")
        return sorted(keys)

    def get_key_type(self, key):
        return self.connection.type(key)

    def get_ttl(self, key):
        return self.connection.ttl(key)
