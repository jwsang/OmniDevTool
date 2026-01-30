from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QMessageBox, QInputDialog, 
                               QSplitter, QTabWidget, QLabel, QScrollArea)
from PySide6.QtGui import QPainter, QFont, QColor, QFontMetrics, QKeyEvent, QPaintEvent, QIcon
from PySide6.QtCore import Qt, QTimer, QSize, Signal
from .emulator import TerminalEmulator
from .client import SSHClient
from .components import SessionTree, FileExplorer

class TerminalRenderWidget(QWidget):
    """
    终端渲染画布
    负责绘制来自 Emulator 的字符内容，并捕获键盘事件发送给 SSH Client。
    """
    def __init__(self, emulator: TerminalEmulator, client: SSHClient, parent=None):
        super().__init__(parent)
        self.emulator = emulator
        self.client = client
        
        # 启用键盘焦点
        self.setFocusPolicy(Qt.StrongFocus)
        self.setMouseTracking(True)
        
        # 字体设置
        self.font = QFont("Consolas", 11)
        self.font.setStyleHint(QFont.Monospace)
        self.font_metrics = QFontMetrics(self.font)
        
        # 计算字符尺寸
        self.char_width = self.font_metrics.horizontalAdvance('W')
        self.char_height = self.font_metrics.height()
        
        # 颜色配置 (UI3.md - Light)
        self.bg_color = QColor("#ffffff")
        self.fg_color = QColor("#333333")
        self.cursor_color = QColor("#333333")
        
        # 光标闪烁定时器
        self.cursor_visible = True
        self.blink_timer = QTimer(self)
        self.blink_timer.timeout.connect(self._toggle_cursor)
        self.blink_timer.start(500)

        # 绑定 emulator 更新信号
        self.emulator.screen_updated.connect(self.update)

    def _toggle_cursor(self):
        self.cursor_visible = not self.cursor_visible
        self.update()

    def paintEvent(self, event: QPaintEvent):
        painter = QPainter(self)
        painter.fillRect(self.rect(), self.bg_color)
        painter.setFont(self.font)
        painter.setPen(self.fg_color)
        
        buffer = self.emulator.get_buffer()
        cursor_x, cursor_y = self.emulator.get_cursor()
        
        for row_idx, line in enumerate(buffer):
            y = (row_idx + 1) * self.char_height
            painter.drawText(0, y - self.font_metrics.descent(), line)
            
            if self.cursor_visible and row_idx == cursor_y:
                cx = cursor_x * self.char_width
                cy = row_idx * self.char_height
                painter.save()
                painter.setCompositionMode(QPainter.CompositionMode_Difference)
                painter.fillRect(cx, cy, self.char_width, self.char_height, self.cursor_color)
                painter.restore()

    def keyPressEvent(self, event: QKeyEvent):
        text = event.text()
        key = event.key()
        
        if key == Qt.Key_Backspace:
            self.client.write('\x08')
        elif key == Qt.Key_Return or key == Qt.Key_Enter:
            self.client.write('\r')
        elif key == Qt.Key_Tab:
            self.client.write('\t')
        elif key == Qt.Key_Up:
            self.client.write('\x1b[A')
        elif key == Qt.Key_Down:
            self.client.write('\x1b[B')
        elif key == Qt.Key_Right:
            self.client.write('\x1b[C')
        elif key == Qt.Key_Left:
            self.client.write('\x1b[D')
        elif text:
            self.client.write(text)
        
        event.accept()

    def resizeEvent(self, event):
        cols = event.size().width() // self.char_width
        rows = event.size().height() // self.char_height
        
        if cols > 0 and rows > 0:
            self.emulator.resize(cols, rows)
            self.client.resize_pty(cols, rows)
        
        super().resizeEvent(event)

class SingleTerminalSession(QWidget):
    """
    单个终端会话 Tab 页
    """
    session_ready = Signal() # 连接成功信号

    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        
        self.client = SSHClient()
        self.emulator = TerminalEmulator()
        self.render_widget = TerminalRenderWidget(self.emulator, self.client)
        
        self.layout.addWidget(self.render_widget)
        
        self.client.data_received.connect(self.emulator.feed)
        self.client.connected.connect(self._on_connected)
        self.client.error_occurred.connect(self._on_error)
        
        self.host = "Local"

    def connect_to_host(self, host, port, user, password):
        self.host = host
        self.client.connect(host, port, user, password)

    def _on_connected(self):
        self.render_widget.setFocus()
        self.session_ready.emit()

    def _on_error(self, msg):
        QMessageBox.critical(self, "连接错误", f"无法连接到服务器:\n{msg}")

class TerminalWidget(QWidget):
    """
    终端模块主界面 (仿 WindTerm 布局)
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()
        self._connect_signals()

    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # 主分割器 (左右)
        self.main_splitter = QSplitter(Qt.Horizontal)
        
        # === 左侧边栏 (会话/文件) ===
        self.left_tabs = QTabWidget()
        self.left_tabs.setTabPosition(QTabWidget.South)
        self.left_tabs.setFixedWidth(250)
        
        self.session_tree = SessionTree()
        self.file_explorer = FileExplorer()
        
        self.left_tabs.addTab(self.session_tree, "会话")
        self.left_tabs.addTab(self.file_explorer, "文件")
        
        self.main_splitter.addWidget(self.left_tabs)
        
        # === 中间终端区域 ===
        self.terminal_tabs = QTabWidget()
        self.terminal_tabs.setTabsClosable(True)
        self.terminal_tabs.tabCloseRequested.connect(self._close_tab)
        self.terminal_tabs.currentChanged.connect(self._on_tab_changed)
        
        self.main_splitter.addWidget(self.terminal_tabs)
        
        # === 右侧边栏 (历史/大纲) ===
        self.right_tabs = QTabWidget()
        self.right_tabs.setTabPosition(QTabWidget.South)
        self.right_tabs.setFixedWidth(200)
        
        # 历史记录 (暂用简单列表代替)
        self.history_widget = QLabel("Command History\n(Not implemented yet)")
        self.history_widget.setAlignment(Qt.AlignCenter)
        self.right_tabs.addTab(self.history_widget, "历史命令")
        
        self.main_splitter.addWidget(self.right_tabs)
        
        # 设置分割比例
        self.main_splitter.setStretchFactor(1, 1) # 中间区域自适应
        
        main_layout.addWidget(self.main_splitter)
        
        # 默认打开一个空 Tab
        self._add_new_tab("Local Shell")

    def _connect_signals(self):
        self.session_tree.session_selected.connect(self._create_session)

    def _create_session(self, session_data):
        if session_data["type"] == "local":
            self._add_new_tab(session_data["name"])
        elif session_data["type"] == "ssh":
            # 弹出密码框 (如果未保存)
            pwd, ok = QInputDialog.getText(self, "SSH Password", f"Password for {session_data['user']}@{session_data['host']}:", mode=QInputDialog.Password)
            if ok:
                tab = self._add_new_tab(session_data["name"])
                port = int(session_data.get("port", 22))
                tab.connect_to_host(session_data["host"], port, session_data["user"], pwd)

    def _add_new_tab(self, name):
        term = SingleTerminalSession()
        index = self.terminal_tabs.addTab(term, name)
        self.terminal_tabs.setCurrentIndex(index)
        
        # 连接成功后尝试加载 SFTP
        term.session_ready.connect(lambda: self._try_attach_sftp(term))
        return term

    def _close_tab(self, index):
        widget = self.terminal_tabs.widget(index)
        if widget:
            widget.client.close()
            self.terminal_tabs.removeTab(index)

    def _on_tab_changed(self, index):
        if index >= 0:
            widget = self.terminal_tabs.widget(index)
            self._try_attach_sftp(widget)

    def _try_attach_sftp(self, terminal_widget):
        """尝试将当前终端的 SFTP 挂载到文件管理器"""
        if terminal_widget.client.client: # 检查是否已连接
            sftp = terminal_widget.client.open_sftp()
            if sftp:
                self.file_explorer.set_sftp(sftp)
                self.left_tabs.setCurrentWidget(self.file_explorer)
        else:
            self.file_explorer.set_sftp(None)
