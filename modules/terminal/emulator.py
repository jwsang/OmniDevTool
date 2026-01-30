import pyte
from PySide6.QtCore import QObject, Signal

class TerminalEmulator(QObject):
    """
    终端仿真器
    封装 pyte 库，维护虚拟屏幕的状态（字符矩阵、光标位置）。
    """
    # 屏幕更新信号
    screen_updated = Signal()

    def __init__(self, cols=80, rows=24):
        super().__init__()
        self.cols = cols
        self.rows = rows
        
        # pyte 屏幕实例
        self.screen = pyte.Screen(cols, rows)
        
        # pyte 数据流处理器
        self.stream = pyte.Stream(self.screen)
        
        # 配置: 允许 256 色等
        self.screen.set_mode(pyte.modes.LNM) # Line Feed/New Line Mode

    def feed(self, data: bytes):
        """
        向仿真器输入原始数据 (来自 SSH 服务器)
        """
        # pyte 接收 unicode 字符串
        try:
            text = data.decode('utf-8', errors='replace')
            self.stream.feed(text)
            self.screen_updated.emit()
        except Exception as e:
            print(f"Emulator feed error: {e}")

    def resize(self, cols, rows):
        """
        调整屏幕大小
        """
        self.cols = cols
        self.rows = rows
        self.screen.resize(rows, cols)
        self.screen_updated.emit()

    def get_buffer(self):
        """
        获取当前屏幕的字符缓冲区
        返回: list[str] (每行文本)
        """
        return self.screen.display

    def get_cursor(self):
        """
        获取光标位置
        返回: (x, y)
        """
        return self.screen.cursor.x, self.screen.cursor.y
