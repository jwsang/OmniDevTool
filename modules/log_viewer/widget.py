from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                               QLineEdit, QFileDialog, QLabel, QProgressBar)
from PySide6.QtCore import Qt
from ui.components.smart_table import SmartTable
from .loader import LogLoader

class LogViewerWidget(QWidget):
    """
    日志查看器主面板
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.loader = LogLoader()
        
        self._init_ui()
        self._connect_signals()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        
        # 1. 工具栏
        toolbar = QHBoxLayout()
        
        self.btn_open = QPushButton("打开日志文件")
        self.btn_open.clicked.connect(self._open_file_dialog)
        
        self.lbl_status = QLabel("未加载文件")
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setRange(0, 0) # Indeterminate mode
        
        toolbar.addWidget(self.btn_open)
        toolbar.addWidget(self.lbl_status)
        toolbar.addWidget(self.progress_bar)
        toolbar.addStretch()
        
        layout.addLayout(toolbar)
        
        # 2. 搜索栏 (预留)
        # search_layout = QHBoxLayout()
        # self.txt_search = QLineEdit()
        # self.txt_search.setPlaceholderText("输入关键词过滤 (Regex)...")
        # search_layout.addWidget(self.txt_search)
        # layout.addLayout(search_layout)
        
        # 3. 表格区域
        self.table = SmartTable()
        layout.addWidget(self.table)

    def _connect_signals(self):
        self.loader.indexing_progress.connect(self._on_indexing_progress)
        self.loader.indexing_finished.connect(self._on_indexing_finished)

    def _open_file_dialog(self):
        path, _ = QFileDialog.getOpenFileName(self, "选择日志文件", "", "Log Files (*.log *.txt);;All Files (*.*)")
        if path:
            self._load_file(path)

    def _load_file(self, path):
        self.lbl_status.setText(f"正在建立索引: {path}...")
        self.progress_bar.setVisible(True)
        self.btn_open.setEnabled(False)
        
        # 启动加载
        success = self.loader.load_file(path)
        if not success:
            self.lbl_status.setText("打开文件失败")
            self.progress_bar.setVisible(False)
            self.btn_open.setEnabled(True)

    def _on_indexing_progress(self, current_lines, scanned_bytes):
        # 更新状态
        self.lbl_status.setText(f"正在扫描: {current_lines} 行...")

    def _on_indexing_finished(self, total_lines):
        self.progress_bar.setVisible(False)
        self.btn_open.setEnabled(True)
        self.lbl_status.setText(f"就绪: 共 {total_lines} 行")
        
        # 绑定数据模型
        self.table.set_loader(self.loader)
