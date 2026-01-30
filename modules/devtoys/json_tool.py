import json
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPlainTextEdit, 
                               QPushButton, QLabel, QMessageBox, QSplitter)
from PySide6.QtCore import Qt

class JsonTool(QWidget):
    """
    JSON 格式化与校验工具
    """
    def __init__(self):
        super().__init__()
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        
        # 顶部按钮栏
        btn_layout = QHBoxLayout()
        self.btn_format = QPushButton("格式化 (Pretty)")
        self.btn_format.clicked.connect(self._do_format)
        
        self.btn_minify = QPushButton("压缩 (Minify)")
        self.btn_minify.clicked.connect(self._do_minify)
        
        self.btn_clear = QPushButton("清空")
        self.btn_clear.clicked.connect(self._do_clear)

        btn_layout.addWidget(self.btn_format)
        btn_layout.addWidget(self.btn_minify)
        btn_layout.addWidget(self.btn_clear)
        btn_layout.addStretch()
        
        layout.addLayout(btn_layout)
        
        # 左右分栏 (输入 -> 输出)
        # 简化版：单一大输入框，直接原地格式化
        self.editor = QPlainTextEdit()
        self.editor.setPlaceholderText("在此粘贴 JSON 字符串...")
        self.editor.setStyleSheet("font-family: Consolas; font-size: 14px;")
        
        layout.addWidget(self.editor)
        
        # 底部状态栏
        self.lbl_status = QLabel("Ready")
        layout.addWidget(self.lbl_status)

    def _do_format(self):
        text = self.editor.toPlainText().strip()
        if not text: return
        
        try:
            obj = json.loads(text)
            formatted = json.dumps(obj, indent=4, ensure_ascii=False)
            self.editor.setPlainText(formatted)
            self.lbl_status.setText("格式化成功")
            self.lbl_status.setStyleSheet("color: #4CAF50")
        except Exception as e:
            self.lbl_status.setText(f"错误: {e}")
            self.lbl_status.setStyleSheet("color: #F44336")

    def _do_minify(self):
        text = self.editor.toPlainText().strip()
        if not text: return
        
        try:
            obj = json.loads(text)
            minified = json.dumps(obj, separators=(',', ':'), ensure_ascii=False)
            self.editor.setPlainText(minified)
            self.lbl_status.setText("压缩成功")
            self.lbl_status.setStyleSheet("color: #4CAF50")
        except Exception as e:
            self.lbl_status.setText(f"错误: {e}")
            self.lbl_status.setStyleSheet("color: #F44336")

    def _do_clear(self):
        self.editor.clear()
        self.lbl_status.setText("Ready")
        self.lbl_status.setStyleSheet("color: #666666")
