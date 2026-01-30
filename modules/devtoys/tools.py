
import uuid
import hashlib
import urllib.parse
import html
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPlainTextEdit, 
                               QPushButton, QLabel, QGroupBox, QSpinBox, QComboBox, QFormLayout)
from PySide6.QtCore import Qt

class UuidTool(QWidget):
    """UUID 生成器"""
    def __init__(self):
        super().__init__()
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        
        # Controls
        controls_layout = QHBoxLayout()
        self.btn_generate = QPushButton("生成 UUID")
        self.btn_generate.clicked.connect(self._generate)
        self.count_spin = QSpinBox()
        self.count_spin.setRange(1, 100)
        self.count_spin.setValue(1)
        self.hyphen_check = QComboBox()
        self.hyphen_check.addItems(["带连字符 (-)", "不带连字符"])
        
        controls_layout.addWidget(QLabel("数量:"))
        controls_layout.addWidget(self.count_spin)
        controls_layout.addWidget(self.hyphen_check)
        controls_layout.addWidget(self.btn_generate)
        controls_layout.addStretch()
        
        layout.addLayout(controls_layout)
        
        # Output
        self.output_edit = QPlainTextEdit()
        layout.addWidget(self.output_edit)
        
        self._generate()

    def _generate(self):
        count = self.count_spin.value()
        hyphens = self.hyphen_check.currentIndex() == 0
        
        results = []
        for _ in range(count):
            u = str(uuid.uuid4())
            if not hyphens:
                u = u.replace("-", "")
            results.append(u)
            
        self.output_edit.setPlainText("\n".join(results))


class UrlTool(QWidget):
    """URL 编码/解码工具"""
    def __init__(self):
        super().__init__()
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        
        # Input
        group_in = QGroupBox("输入")
        layout_in = QVBoxLayout(group_in)
        self.input_edit = QPlainTextEdit()
        layout_in.addWidget(self.input_edit)
        layout.addWidget(group_in)
        
        # Actions
        btn_layout = QHBoxLayout()
        self.btn_encode = QPushButton("↓ 编码 (Encode)")
        self.btn_encode.clicked.connect(self._do_encode)
        self.btn_decode = QPushButton("↓ 解码 (Decode)")
        self.btn_decode.clicked.connect(self._do_decode)
        
        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_encode)
        btn_layout.addWidget(self.btn_decode)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        # Output
        group_out = QGroupBox("输出")
        layout_out = QVBoxLayout(group_out)
        self.output_edit = QPlainTextEdit()
        layout_out.addWidget(self.output_edit)
        layout.addWidget(group_out)

    def _do_encode(self):
        text = self.input_edit.toPlainText()
        res = urllib.parse.quote(text)
        self.output_edit.setPlainText(res)

    def _do_decode(self):
        text = self.input_edit.toPlainText()
        res = urllib.parse.unquote(text)
        self.output_edit.setPlainText(res)


class HashTool(QWidget):
    """哈希生成工具"""
    def __init__(self):
        super().__init__()
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        
        # Input
        layout.addWidget(QLabel("输入文本:"))
        self.input_edit = QPlainTextEdit()
        self.input_edit.textChanged.connect(self._calculate)
        layout.addWidget(self.input_edit)
        
        # Output
        form_layout = QFormLayout()
        self.md5_edit = QPlainTextEdit()
        self.md5_edit.setMaximumHeight(60)
        self.sha1_edit = QPlainTextEdit()
        self.sha1_edit.setMaximumHeight(60)
        self.sha256_edit = QPlainTextEdit()
        self.sha256_edit.setMaximumHeight(60)
        
        form_layout.addRow("MD5:", self.md5_edit)
        form_layout.addRow("SHA1:", self.sha1_edit)
        form_layout.addRow("SHA256:", self.sha256_edit)
        
        layout.addLayout(form_layout)

    def _calculate(self):
        text = self.input_edit.toPlainText().encode('utf-8')
        
        self.md5_edit.setPlainText(hashlib.md5(text).hexdigest())
        self.sha1_edit.setPlainText(hashlib.sha1(text).hexdigest())
        self.sha256_edit.setPlainText(hashlib.sha256(text).hexdigest())

class LoremIpsumTool(QWidget):
    """Lorem Ipsum 生成器"""
    def __init__(self):
        super().__init__()
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        
        # Controls
        controls = QHBoxLayout()
        self.btn_gen = QPushButton("生成")
        self.btn_gen.clicked.connect(self._generate)
        controls.addWidget(self.btn_gen)
        controls.addStretch()
        layout.addLayout(controls)
        
        self.output = QPlainTextEdit()
        layout.addWidget(self.output)
        self._generate()

    def _generate(self):
        text = "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat."
        self.output.setPlainText(text * 5)

class HtmlTool(QWidget):
    """HTML 编码/解码工具"""
    def __init__(self):
        super().__init__()
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        
        # Input
        group_in = QGroupBox("输入")
        layout_in = QVBoxLayout(group_in)
        self.input_edit = QPlainTextEdit()
        layout_in.addWidget(self.input_edit)
        layout.addWidget(group_in)
        
        # Actions
        btn_layout = QHBoxLayout()
        self.btn_encode = QPushButton("↓ 编码 (Encode)")
        self.btn_encode.clicked.connect(self._do_encode)
        self.btn_decode = QPushButton("↓ 解码 (Decode)")
        self.btn_decode.clicked.connect(self._do_decode)
        
        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_encode)
        btn_layout.addWidget(self.btn_decode)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        # Output
        group_out = QGroupBox("输出")
        layout_out = QVBoxLayout(group_out)
        self.output_edit = QPlainTextEdit()
        layout_out.addWidget(self.output_edit)
        layout.addWidget(group_out)

    def _do_encode(self):
        text = self.input_edit.toPlainText()
        res = html.escape(text)
        self.output_edit.setPlainText(res)

    def _do_decode(self):
        text = self.input_edit.toPlainText()
        res = html.unescape(text)
        self.output_edit.setPlainText(res)
