from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                               QLineEdit, QComboBox, QTextEdit, QTabWidget, 
                               QLabel, QSplitter, QTableWidget, QTableWidgetItem, 
                               QHeaderView, QListWidget, QListWidgetItem, QMenu, QMessageBox, QFileDialog,
                               QTreeWidget, QTreeWidgetItem, QToolButton, QFrame, QCheckBox)
from PySide6.QtCore import Qt, QThreadPool, QSize, Slot, Signal
from PySide6.QtGui import QColor, QSyntaxHighlighter, QTextCharFormat, QFont, QIcon, QAction, QClipboard, QGuiApplication
import json
import os
from datetime import datetime
from .request_engine import RequestWorker
from .storage import StorageManager
from .variable_engine import VariableEngine
from .utils import generate_curl

class JsonHighlighter(QSyntaxHighlighter):
    """
    简单的 JSON 语法高亮
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.key_format = QTextCharFormat()
        self.key_format.setForeground(QColor("#0451a5")) # Dark Blue
        
        self.value_format = QTextCharFormat()
        self.value_format.setForeground(QColor("#a31515")) # Dark Red
        
        self.number_format = QTextCharFormat()
        self.number_format.setForeground(QColor("#098658")) # Dark Green

    def highlightBlock(self, text):
        # 非常简化的实现，仅作演示
        pass

class RequestTab(QWidget):
    """
    单个请求标签页
    """
    def __init__(self, storage, variable_engine, parent=None):
        super().__init__(parent)
        self.storage = storage
        self.variable_engine = variable_engine
        self.thread_pool = QThreadPool.globalInstance()
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        # === 1. Top Request Bar ===
        req_bar = QHBoxLayout()
        req_bar.setSpacing(8)

        # Method
        self.combo_method = QComboBox()
        self.combo_method.addItems(["GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"])
        self.combo_method.setFixedWidth(100)
        self.combo_method.setStyleSheet("font-weight: bold;")
        
        # URL
        self.input_url = QLineEdit()
        self.input_url.setPlaceholderText("请输入接口地址")
        self.input_url.setStyleSheet("""
            QLineEdit {
                padding: 6px;
                border: 1px solid #e0e0e0;
                border-radius: 4px;
            }
        """)

        # Send Button
        self.btn_send = QPushButton("发送")
        self.btn_send.setCursor(Qt.PointingHandCursor)
        self.btn_send.setFixedSize(80, 32)
        self.btn_send.setStyleSheet("""
            QPushButton {
                background-color: #409eff;
                color: white;
                border: none;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #66b1ff;
            }
            QPushButton:pressed {
                background-color: #3a8ee6;
            }
        """)
        self.btn_send.clicked.connect(self._send_request)

        # Save Button
        self.btn_save = QPushButton("保存")
        self.btn_save.setCursor(Qt.PointingHandCursor)
        self.btn_save.setFixedSize(60, 32)
        self.btn_save.setStyleSheet("""
            QPushButton {
                background-color: white;
                color: #606266;
                border: 1px solid #dcdfe6;
                border-radius: 4px;
            }
            QPushButton:hover {
                color: #409eff;
                border-color: #c6e2ff;
                background-color: #ecf5ff;
            }
        """)

        req_bar.addWidget(self.combo_method)
        req_bar.addWidget(self.input_url)
        req_bar.addWidget(self.btn_send)
        req_bar.addWidget(self.btn_save)
        
        layout.addLayout(req_bar)

        # === 2. Main Splitter (Request / Response) ===
        # Note: In Apifox, Response is below Request usually, or side-by-side. 
        # Vertical splitter is standard.
        self.splitter = QSplitter(Qt.Vertical)
        self.splitter.setHandleWidth(1)
        self.splitter.setStyleSheet("""
            QSplitter::handle {
                background-color: #e0e0e0;
            }
        """)

        # --- Request Details Section ---
        req_widget = QWidget()
        req_layout = QVBoxLayout(req_widget)
        req_layout.setContentsMargins(0, 0, 0, 0)
        
        self.req_tabs = QTabWidget()
        self.req_tabs.setStyleSheet("""
            QTabWidget::pane {
                border-top: 1px solid #e0e0e0;
            }
            QTabBar::tab {
                padding: 8px 16px;
                color: #606266;
                background: transparent;
                border-bottom: 2px solid transparent;
            }
            QTabBar::tab:selected {
                color: #409eff;
                border-bottom: 2px solid #409eff;
            }
            QTabBar::tab:hover {
                color: #409eff;
            }
        """)

        # Params Tab
        self.table_params = self._create_key_value_table()
        self.req_tabs.addTab(self.table_params, "Params")

        # Body Tab
        self.text_body = QTextEdit()
        self.text_body.setPlaceholderText("Request Body (JSON)")
        self.text_body.setFont(QFont("Consolas", 10))
        self.text_body.setStyleSheet("border: none;")
        self.req_tabs.addTab(self.text_body, "Body")

        # Headers Tab
        self.table_headers = self._create_key_value_table()
        self._add_row(self.table_headers, "User-Agent", "OmniDevTool/1.0")
        self.req_tabs.addTab(self.table_headers, "Headers")
        
        # Auth Tab (Placeholder)
        auth_widget = QLabel("Authorization settings (Coming Soon)")
        auth_widget.setAlignment(Qt.AlignCenter)
        self.req_tabs.addTab(auth_widget, "Auth")

        req_layout.addWidget(self.req_tabs)
        self.splitter.addWidget(req_widget)

        # --- Response Section ---
        resp_widget = QWidget()
        resp_layout = QVBoxLayout(resp_widget)
        resp_layout.setContentsMargins(0, 0, 0, 0)

        # Response Status Bar
        self.resp_bar = QHBoxLayout()
        self.lbl_status = QLabel("")
        self.resp_bar.addWidget(self.lbl_status)
        self.resp_bar.addStretch()
        
        resp_layout.addLayout(self.resp_bar)

        self.resp_tabs = QTabWidget()
        self.resp_tabs.setStyleSheet(self.req_tabs.styleSheet())

        # Response Body
        self.text_response = QTextEdit()
        self.text_response.setReadOnly(True)
        self.text_response.setFont(QFont("Consolas", 10))
        self.text_response.setStyleSheet("border: none;")
        self.resp_tabs.addTab(self.text_response, "Body")

        # Response Headers
        self.text_resp_headers = QTextEdit()
        self.text_resp_headers.setReadOnly(True)
        self.text_resp_headers.setFont(QFont("Consolas", 10))
        self.text_resp_headers.setStyleSheet("border: none;")
        self.resp_tabs.addTab(self.text_resp_headers, "Header")
        
        # Console (Placeholder)
        console_widget = QLabel("Console Output (Coming Soon)")
        console_widget.setAlignment(Qt.AlignCenter)
        self.resp_tabs.addTab(console_widget, "控制台")

        resp_layout.addWidget(self.resp_tabs)
        self.splitter.addWidget(resp_widget)

        # Set initial sizes
        self.splitter.setStretchFactor(0, 1) # Request
        self.splitter.setStretchFactor(1, 1) # Response
        
        layout.addWidget(self.splitter)

    def _create_key_value_table(self):
        table = QTableWidget(5, 4)
        table.setColumnCount(4)
        table.setHorizontalHeaderLabels(["", "参数名", "参数值", "说明"])
        table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        table.setColumnWidth(0, 30) # Checkbox column
        table.verticalHeader().setVisible(False)
        table.setShowGrid(False)
        table.setStyleSheet("""
            QTableWidget {
                border: none;
                background-color: white;
            }
            QHeaderView::section {
                background-color: white;
                border: none;
                border-bottom: 1px solid #e0e0e0;
                padding: 4px;
                font-weight: normal;
                color: #909399;
            }
            QTableWidget::item {
                border-bottom: 1px solid #f0f0f0;
                padding: 4px;
            }
        """)
        
        # Init empty rows with checkboxes
        for r in range(5):
            self._init_table_row(table, r)
            
        return table

    def _init_table_row(self, table, row):
        # Checkbox
        chk_item = QTableWidgetItem()
        chk_item.setCheckState(Qt.Checked)
        table.setItem(row, 0, chk_item)

    def _add_row(self, table, key, value):
        # Find first empty row
        row_to_use = -1
        for row in range(table.rowCount()):
            item = table.item(row, 1)
            if not item or not item.text():
                row_to_use = row
                break
        
        if row_to_use == -1:
            row_to_use = table.rowCount()
            table.insertRow(row_to_use)
            self._init_table_row(table, row_to_use)
            
        table.setItem(row_to_use, 1, QTableWidgetItem(key))
        table.setItem(row_to_use, 2, QTableWidgetItem(value))

    def _get_table_data(self, table):
        data = {}
        for row in range(table.rowCount()):
            # Check enabled
            chk = table.item(row, 0)
            if not chk or chk.checkState() != Qt.Checked:
                continue
                
            key_item = table.item(row, 1)
            val_item = table.item(row, 2)
            if key_item and val_item and key_item.text().strip():
                data[key_item.text().strip()] = val_item.text().strip()
        return data

    def _send_request(self):
        raw_url = self.input_url.text().strip()
        if not raw_url:
            QMessageBox.warning(self, "Warning", "URL cannot be empty")
            return
            
        # 1. Variable Substitution
        url = self.variable_engine.replace(raw_url)
        if not url.startswith("http") and not url.startswith("{{"):
             url = "http://" + url
        url = self.variable_engine.replace(url)

        method = self.combo_method.currentText()
        
        raw_headers = self._get_table_data(self.table_headers)
        headers = self.variable_engine.replace_dict(raw_headers)
        
        raw_params = self._get_table_data(self.table_params)
        params = self.variable_engine.replace_dict(raw_params)
        
        body_text = self.text_body.toPlainText().strip()
        body_processed = self.variable_engine.replace(body_text)
        
        json_body = None
        data_body = None
        
        if body_processed:
            try:
                json_body = json.loads(body_processed)
            except:
                data_body = body_processed

        self.btn_send.setEnabled(False)
        self.btn_send.setText("发送中...")
        self.text_response.clear()
        
        # Store for history
        self.current_request_data = {
            "method": method,
            "url": raw_url,
            "headers": raw_headers,
            "params": raw_params,
            "body": body_text
        }

        worker = RequestWorker(method, url, headers=headers, params=params, data=data_body, json=json_body)
        worker.signals.finished.connect(self._on_request_finished)
        worker.signals.error.connect(self._on_request_error)
        
        self.thread_pool.start(worker)

    def _on_request_finished(self, response):
        self.btn_send.setEnabled(True)
        self.btn_send.setText("发送")
        
        # Status
        status_code = response.status_code
        time_ms = response.elapsed_ms
        size_bytes = len(response.content)
        size_kb = size_bytes / 1024
        
        color = "#67c23a" if 200 <= status_code < 300 else "#f56c6c"
        self.lbl_status.setText(f'<span style="color:{color}">{status_code}</span>  {time_ms:.0f}ms  {size_kb:.2f}KB')
        
        # Body
        resp_text = ""
        try:
            json_data = response.json()
            resp_text = json.dumps(json_data, indent=2, ensure_ascii=False)
            self.text_response.setPlainText(resp_text)
        except:
            resp_text = response.text
            self.text_response.setPlainText(resp_text)
            
        # Headers
        headers_text = "\n".join([f"{k}: {v}" for k, v in response.headers.items()])
        self.text_resp_headers.setPlainText(headers_text)
        
        # Save History (via parent/signal or direct storage if shared)
        resp_summary = {
            "status": status_code,
            "time_ms": int(time_ms),
            "size_kb": round(size_kb, 2)
        }
        
        self.storage.add_history(self.current_request_data, resp_summary)
        # Notify parent to update history list
        # We can define a signal here if needed

    def _on_request_error(self, error_msg):
        self.btn_send.setEnabled(True)
        self.btn_send.setText("发送")
        self.lbl_status.setText(f'<span style="color:#f56c6c">Error</span>')
        self.text_response.setPlainText(f"Request Failed:\n{error_msg}")


class QuantumLinkWidget(QWidget):
    """
    QuantumLink 主界面 (Refactored)
    """
    def __init__(self):
        super().__init__()
        self.storage = StorageManager()
        self.variable_engine = VariableEngine({})
        self._init_ui()
        self._load_environments()
        self._load_history()

    def _init_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # === 1. Left Sidebar (Collections/History) ===
        sidebar_widget = QWidget()
        sidebar_widget.setFixedWidth(260)
        sidebar_widget.setStyleSheet("background-color: #f8f9fa; border-right: 1px solid #e0e0e0;")
        sidebar_layout = QVBoxLayout(sidebar_widget)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)

        # Header Area
        header_layout = QVBoxLayout()
        header_layout.setContentsMargins(10, 10, 10, 10)
        
        # Title
        lbl_title = QLabel("接口管理")
        lbl_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #303133;")
        header_layout.addWidget(lbl_title)
        
        # Search Box
        search_layout = QHBoxLayout()
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("搜索接口...")
        self.search_box.setStyleSheet("border-radius: 4px; border: 1px solid #dcdfe6; padding: 4px;")
        
        btn_add = QToolButton()
        btn_add.setText("+")
        btn_add.setStyleSheet("border: none; background: #409eff; color: white; border-radius: 4px;")
        btn_add.setFixedSize(24, 24)
        
        search_layout.addWidget(self.search_box)
        search_layout.addWidget(btn_add)
        header_layout.addLayout(search_layout)
        
        sidebar_layout.addLayout(header_layout)

        # Tree Widget (Collections + History)
        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.setStyleSheet("""
            QTreeWidget {
                background-color: transparent;
                border: none;
            }
            QTreeWidget::item {
                padding: 6px;
            }
            QTreeWidget::item:hover {
                background-color: #e6f7ff;
            }
            QTreeWidget::item:selected {
                background-color: #e6f7ff;
                color: #409eff;
            }
        """)
        self.tree.itemDoubleClicked.connect(self._on_tree_item_double_clicked)
        sidebar_layout.addWidget(self.tree)

        main_layout.addWidget(sidebar_widget)

        # === 2. Right Content Area ===
        content_widget = QWidget()
        content_widget.setStyleSheet("background-color: white;")
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)
        
        # Environment Bar
        env_bar = QHBoxLayout()
        env_bar.setContentsMargins(10, 5, 10, 5)
        
        self.combo_env = QComboBox()
        self.combo_env.setFixedWidth(200)
        self.combo_env.setStyleSheet("border: none; background: transparent; color: #606266;")
        self.combo_env.currentIndexChanged.connect(self._on_env_changed)
        
        env_bar.addStretch()
        env_bar.addWidget(QLabel("Env:"))
        env_bar.addWidget(self.combo_env)
        
        content_layout.addLayout(env_bar)

        # Request Tabs
        self.main_tabs = QTabWidget()
        self.main_tabs.setTabsClosable(True)
        self.main_tabs.tabCloseRequested.connect(self._close_tab)
        self.main_tabs.setStyleSheet("""
            QTabWidget::pane {
                border-top: 1px solid #e0e0e0;
            }
            QTabBar::tab {
                min-width: 100px;
                padding: 8px;
                background: #f5f7fa;
                border-right: 1px solid #e4e7ed;
                border-bottom: 1px solid #e4e7ed;
            }
            QTabBar::tab:selected {
                background: white;
                border-bottom: 1px solid white;
            }
        """)
        
        content_layout.addWidget(self.main_tabs)
        main_layout.addWidget(content_widget)

        # Add initial tab
        self._add_new_tab()
        
        # Connect btn_add to new tab
        btn_add.clicked.connect(self._add_new_tab)

    def _add_new_tab(self, name="New Request"):
        tab = RequestTab(self.storage, self.variable_engine)
        index = self.main_tabs.addTab(tab, name)
        self.main_tabs.setCurrentIndex(index)
        return tab

    def _close_tab(self, index):
        if self.main_tabs.count() > 1:
            self.main_tabs.removeTab(index)

    def _load_environments(self):
        self.combo_env.clear()
        envs = self.storage.get_environments()
        for name in envs:
            self.combo_env.addItem(name)
        if "dev" in envs:
            self.combo_env.setCurrentText("dev")
        self._on_env_changed()

    def _on_env_changed(self):
        env_name = self.combo_env.currentText()
        envs = self.storage.get_environments()
        data = envs.get(env_name, {})
        self.variable_engine = VariableEngine(data)
        
        # Update all open tabs
        for i in range(self.main_tabs.count()):
            tab = self.main_tabs.widget(i)
            if isinstance(tab, RequestTab):
                tab.variable_engine = self.variable_engine

    def _load_history(self):
        self.tree.clear()
        
        # Collections Node (Mock)
        col_node = QTreeWidgetItem(self.tree, ["Collections"])
        col_node.setIcon(0, QIcon.fromTheme("folder"))
        col_node.setExpanded(True)
        
        # History Node
        hist_node = QTreeWidgetItem(self.tree, ["History"])
        hist_node.setExpanded(True)
        
        history = self.storage.get_history()
        # Limit to last 20 for performance
        for entry in history[:20]:
            req = entry['request']
            method = req.get('method', 'GET')
            url = req.get('url', '')
            short_url = url.split('?')[0].split('/')[-1] or url
            
            item = QTreeWidgetItem(hist_node, [f"[{method}] {short_url}"])
            item.setData(0, Qt.UserRole, entry)
            
            # Color code method
            color = "#67c23a" if method == "GET" else "#e6a23c" if method == "POST" else "#909399"
            # item.setForeground(0, QColor(color)) # Simple color

    def _on_tree_item_double_clicked(self, item, column):
        entry = item.data(0, Qt.UserRole)
        if entry:
            tab = self._add_new_tab("History Request")
            req = entry['request']
            
            tab.combo_method.setCurrentText(req.get('method', 'GET'))
            tab.input_url.setText(req.get('url', ''))
            tab.text_body.setPlainText(req.get('body', ''))
            
            # Populate Headers
            tab.table_headers.setRowCount(0)
            tab.table_headers.setRowCount(5)
            for i, (k, v) in enumerate(req.get('headers', {}).items()):
                if i >= 5: tab.table_headers.insertRow(i)
                tab._init_table_row(tab.table_headers, i)
                tab.table_headers.setItem(i, 1, QTableWidgetItem(k))
                tab.table_headers.setItem(i, 2, QTableWidgetItem(v))
                
            # Populate Params
            tab.table_params.setRowCount(0)
            tab.table_params.setRowCount(5)
            for i, (k, v) in enumerate(req.get('params', {}).items()):
                if i >= 5: tab.table_params.insertRow(i)
                tab._init_table_row(tab.table_params, i)
                tab.table_params.setItem(i, 1, QTableWidgetItem(k))
                tab.table_params.setItem(i, 2, QTableWidgetItem(v))
