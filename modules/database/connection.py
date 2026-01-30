from sqlalchemy import create_engine, text, inspect
from sqlalchemy.engine import Engine
from PySide6.QtCore import QObject, Signal
from core.thread_pool import async_helper
import traceback
import urllib.parse

class DBConnection(QObject):
    """
    数据库连接管理器
    使用 SQLAlchemy Core 处理连接和查询。
    """
    connected = Signal()
    error_occurred = Signal(str)
    query_finished = Signal(object, list) # result_proxy, columns

    def __init__(self):
        super().__init__()
        self.engine: Engine = None
        self.connection = None

    def connect(self, db_type, host, port, user, password, db_name):
        """建立数据库连接"""
        # URL Encode user and password to handle special characters
        safe_user = urllib.parse.quote_plus(user)
        safe_password = urllib.parse.quote_plus(password)
        
        url = ""
        if db_type == "MySQL":
            url = f"mysql+pymysql://{safe_user}:{safe_password}@{host}:{port}/{db_name}"
        elif db_type == "PostgreSQL":
            url = f"postgresql+psycopg2://{safe_user}:{safe_password}@{host}:{port}/{db_name}"
        # 这里可以扩展其他数据库类型
        
        if url:
            async_helper.run_async(
                self._connect_sync,
                on_result=self._on_connect_success,
                on_error=self._on_error,
                url=url
            )

    def _connect_sync(self, url):
        self.engine = create_engine(url, pool_recycle=3600)
        self.connection = self.engine.connect()
        return True

    def _on_connect_success(self, result):
        self.connected.emit()

    def _on_error(self, err_info):
        # err_info is (exctype, value, traceback_string)
        # Emit the full traceback or at least value + traceback
        error_msg = f"{err_info[1]}\n\n{err_info[2]}"
        self.error_occurred.emit(error_msg)

    def execute_query(self, sql, callback=None, error_callback=None):
        """执行 SQL 查询"""
        if not self.connection:
            if error_callback:
                error_callback("Not connected")
            return
            
        def success_handler(data):
            rows, keys = data
            if callback:
                callback(rows, keys)
            self.query_finished.emit(rows, keys)
            
        def error_handler(err_info):
            msg = str(err_info[1]) if len(err_info) > 1 else str(err_info)
            if error_callback:
                error_callback(msg)
            self.error_occurred.emit(msg)

        async_helper.run_async(
            self._query_sync,
            on_result=success_handler,
            on_error=error_handler,
            sql=sql
        )

    def _query_sync(self, sql):
        # 使用 text() 包装原生 SQL
        stmt = text(sql)
        result = self.connection.execute(stmt)
        # 获取列名
        keys = list(result.keys())
        # 获取所有行 (对于大结果集应分页，此处简化为全量)
        rows = result.fetchall()
        return rows, keys

    def get_tables(self):
        """获取所有表名"""
        if self.engine:
            insp = inspect(self.engine)
            return insp.get_table_names()
        return []

    def close(self):
        if self.connection:
            self.connection.close()
