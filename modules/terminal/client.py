import paramiko
import time
import socket
from PySide6.QtCore import QObject, Signal
from core.thread_pool import async_helper

class SSHClient(QObject):
    """
    SSH 客户端
    基于 paramiko 实现连接、发送命令和接收数据。
    """
    # 数据接收信号
    data_received = Signal(bytes)
    # 连接状态信号
    connected = Signal()
    disconnected = Signal()
    error_occurred = Signal(str)

    def __init__(self):
        super().__init__()
        self.client = None
        self.channel = None
        self._is_running = False

    def connect(self, host, port, username, password=None, key_filename=None):
        """
        发起连接 (异步)
        """
        async_helper.run_async(
            self._connect_sync,
            on_result=self._on_connect_success,
            on_error=self._on_connect_error,
            host=host, port=port, username=username, 
            password=password, key_filename=key_filename
        )

    def _connect_sync(self, host, port, username, password, key_filename):
        """
        同步连接逻辑 (在工作线程运行)
        """
        self.client = paramiko.SSHClient()
        self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        
        self.client.connect(
            hostname=host,
            port=port,
            username=username,
            password=password,
            key_filename=key_filename,
            timeout=10
        )
        
        # 开启交互式 shell
        self.channel = self.client.invoke_shell(term='xterm', width=80, height=24)
        return True

    def _on_connect_success(self, result):
        """连接成功回调"""
        self._is_running = True
        self.connected.emit()
        # 启动接收循环
        async_helper.run_async(self._receive_loop)

    def _on_connect_error(self, err_info):
        """连接失败回调"""
        exctype, value, tb = err_info
        self.error_occurred.emit(str(value))

    def _receive_loop(self):
        """
        数据接收循环 (在工作线程运行)
        """
        while self._is_running and self.channel and not self.channel.closed:
            try:
                if self.channel.recv_ready():
                    data = self.channel.recv(4096)
                    if not data:
                        break
                    # 发送信号回 UI 线程
                    # 注意: data_received 是线程安全的
                    self.data_received.emit(data)
                else:
                    time.sleep(0.01)
            except Exception as e:
                print(f"SSH receive error: {e}")
                break
        
        self.disconnected.emit()

    def write(self, data: str):
        """发送数据"""
        if self.channel:
            try:
                self.channel.send(data)
            except Exception as e:
                print(f"SSH send error: {e}")

    def resize_pty(self, cols, rows):
        """调整 PTY 大小"""
        if self.channel:
            try:
                self.channel.resize_pty(width=cols, height=rows)
            except Exception as e:
                print(f"SSH resize error: {e}")

    def open_sftp(self):
        """开启 SFTP 会话"""
        if self.client:
            return self.client.open_sftp()
        return None

    def close(self):
        """关闭连接"""
        self._is_running = False
        if self.client:
            self.client.close()
