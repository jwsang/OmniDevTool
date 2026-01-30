from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                               QFileDialog, QPlainTextEdit, QLabel, QSlider, QComboBox)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QColor

class CodeReader(QWidget):
    """
    伪装成代码编辑器的阅读器
    """
    def __init__(self):
        super().__init__()
        self._init_ui()
        self.current_content = ""
        self.page_size = 2000 # 每次加载的字符数
        self.current_pos = 0
        
    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # 顶部工具栏 (尽量低调)
        toolbar = QHBoxLayout()
        toolbar.setContentsMargins(10, 5, 10, 5)
        
        self.btn_open = QPushButton("Open File")
        self.btn_open.clicked.connect(self._open_file)
        self.btn_open.setFixedWidth(80)
        
        self.lbl_status = QLabel("Ready")
        # self.lbl_status.setStyleSheet("color: #555555;")
        
        self.btn_prev = QPushButton("<")
        self.btn_prev.setFixedWidth(30)
        self.btn_prev.clicked.connect(self._prev_page)
        
        self.btn_next = QPushButton(">")
        self.btn_next.setFixedWidth(30)
        self.btn_next.clicked.connect(self._next_page)
        
        # 字体选择
        self.combo_font = QComboBox()
        self.combo_font.addItems(["Consolas", "Courier New", "Arial", "Segoe UI"])
        self.combo_font.currentTextChanged.connect(self._change_font)
        self.combo_font.setFixedWidth(100)
        
        # 伪装模式开关
        self.btn_camo = QPushButton("Camo Mode")
        self.btn_camo.setCheckable(True)
        self.btn_camo.toggled.connect(self._toggle_camo)
        self.btn_camo.setFixedWidth(80)

        toolbar.addWidget(self.btn_open)
        toolbar.addWidget(self.combo_font)
        toolbar.addWidget(self.btn_camo)
        toolbar.addStretch()
        toolbar.addWidget(self.btn_prev)
        toolbar.addWidget(self.lbl_status)
        toolbar.addWidget(self.btn_next)
        
        layout.addLayout(toolbar)
        
        # 文本区域
        self.editor = QPlainTextEdit()
        self.editor.setReadOnly(True)
        layout.addWidget(self.editor)
        
        # 默认字体
        self.font = QFont("Consolas", 11)
        self.editor.setFont(self.font)

    def _open_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Open Text File", "", "Text Files (*.txt);;All Files (*.*)")
        if file_path:
            try:
                # 尝试多种编码读取
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        self.current_content = f.read()
                except UnicodeDecodeError:
                    with open(file_path, 'r', encoding='gbk') as f:
                        self.current_content = f.read()
                        
                self.current_pos = 0
                self._update_display()
                self.lbl_status.setText(f"Loaded: {file_path.split('/')[-1]}")
            except Exception as e:
                self.editor.setPlainText(f"Error loading file: {e}")

    def _update_display(self):
        if not self.current_content:
            return
            
        end_pos = min(self.current_pos + self.page_size, len(self.current_content))
        text_chunk = self.current_content[self.current_pos:end_pos]
        
        # 简单处理：如果是伪装模式，可以在这里添加一些虚假的行号或者注释符号（可选）
        if self.btn_camo.isChecked():
            # 简单地在每一行前面加 Python 注释符
            lines = text_chunk.split('\n')
            camo_text = ""
            for i, line in enumerate(lines):
                if line.strip():
                    # 随机加一些代码样式的缩进
                    prefix = "    " * (i % 3)
                    camo_text += f"{prefix}# {line}\n"
                else:
                    camo_text += "\n"
            self.editor.setPlainText(camo_text)
        else:
            self.editor.setPlainText(text_chunk)
            
        # 更新进度显示
        progress = (self.current_pos / len(self.current_content)) * 100
        self.lbl_status.setText(f"{progress:.1f}%")

    def _prev_page(self):
        if self.current_pos > 0:
            self.current_pos = max(0, self.current_pos - self.page_size)
            self._update_display()

    def _next_page(self):
        if self.current_pos + self.page_size < len(self.current_content):
            self.current_pos += self.page_size
            self._update_display()

    def _change_font(self, font_name):
        self.font.setFamily(font_name)
        self.editor.setFont(self.font)

    def _toggle_camo(self, checked):
        self._update_display()


class RelaxWidget(QWidget):
    """
    摸鱼模块主界面
    """
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.reader = CodeReader()
        layout.addWidget(self.reader)
