import base64
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPlainTextEdit, 
                               QPushButton, QLabel, QGroupBox)

class Base64Tool(QWidget):
    """
    Base64 编码/解码工具
    """
    def __init__(self):
        super().__init__()
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        
        # 输入区
        group_in = QGroupBox("输入 (Plain Text / Base64)")
        layout_in = QVBoxLayout(group_in)
        self.input_edit = QPlainTextEdit()
        layout_in.addWidget(self.input_edit)
        layout.addWidget(group_in)
        
        # 操作栏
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
        
        # 输出区
        group_out = QGroupBox("输出")
        layout_out = QVBoxLayout(group_out)
        self.output_edit = QPlainTextEdit()
        layout_out.addWidget(self.output_edit)
        layout.addWidget(group_out)

    def _do_encode(self):
        text = self.input_edit.toPlainText().encode('utf-8')
        try:
            res = base64.b64encode(text).decode('utf-8')
            self.output_edit.setPlainText(res)
        except Exception as e:
            self.output_edit.setPlainText(f"Error: {e}")

    def _do_decode(self):
        text = self.input_edit.toPlainText().strip().encode('utf-8')
        try:
            res = base64.b64decode(text).decode('utf-8')
            self.output_edit.setPlainText(res)
        except Exception as e:
            self.output_edit.setPlainText(f"Error: {e}")
