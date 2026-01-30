from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QSplitter, 
                               QTreeWidget, QTreeWidgetItem, QPlainTextEdit, QPushButton,
                               QComboBox, QLineEdit, QLabel, QMessageBox, QDialog, 
                               QFormLayout, QSpinBox, QTabWidget, QMenu, QToolBar, QStackedWidget)
from PySide6.QtCore import Qt, Signal, Slot, QSize
from PySide6.QtGui import QIcon, QAction, QColor, QFont, QKeySequence, QShortcut
from .connection import DBConnection
from .result_widget import ResultTable, ResultSetModel
from .storage import DatabaseStorage

class ConnectionDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("新建连接")
        self.resize(400, 300)
        
        layout = QFormLayout(self)
        
        self.name_edit = QLineEdit("New Connection")
        self.type_combo = QComboBox()
        self.type_combo.addItems(["MySQL", "PostgreSQL"])
        
        self.host_edit = QLineEdit("localhost")
        self.port_spin = QSpinBox()
        self.port_spin.setRange(1, 65535)
        self.port_spin.setValue(3306)
        
        self.user_edit = QLineEdit("root")
        self.pwd_edit = QLineEdit()
        self.pwd_edit.setEchoMode(QLineEdit.Password)
        
        self.db_edit = QLineEdit()
        self.db_edit.setPlaceholderText("Optional")
        
        layout.addRow("连接名:", self.name_edit)
        layout.addRow("类型:", self.type_combo)
        layout.addRow("主机:", self.host_edit)
        layout.addRow("端口:", self.port_spin)
        layout.addRow("用户名:", self.user_edit)
        layout.addRow("密码:", self.pwd_edit)
        layout.addRow("默认数据库:", self.db_edit)
        
        btn_box = QHBoxLayout()
        btn_test = QPushButton("测试连接")
        btn_test.clicked.connect(self._test_connection)
        btn_ok = QPushButton("确定")
        btn_ok.clicked.connect(self.accept)
        btn_cancel = QPushButton("取消")
        btn_cancel.clicked.connect(self.reject)
        
        btn_box.addWidget(btn_test)
        btn_box.addStretch()
        btn_box.addWidget(btn_ok)
        btn_box.addWidget(btn_cancel)
        layout.addRow(btn_box)

    def get_data(self):
        return {
            "name": self.name_edit.text(),
            "db_type": self.type_combo.currentText(),
            "host": self.host_edit.text(),
            "port": self.port_spin.value(),
            "user": self.user_edit.text(),
            "password": self.pwd_edit.text(),
            "db_name": self.db_edit.text()
        }

    def _test_connection(self):
        data = self.get_data()
        db = DBConnection()
        db.connected.connect(lambda: self._on_test_success(db))
        db.error_occurred.connect(lambda msg: self._on_test_error(msg, db))
        db.connect(data["db_type"], data["host"], data["port"], data["user"], data["password"], data["db_name"])

    def _on_test_success(self, db):
        QMessageBox.information(self, "Success", "Connection successful!")
        db.close()

    def _on_test_error(self, msg, db):
        QMessageBox.critical(self, "Connection Failed", f"Failed to connect:\n{msg}")
        db.close()

class QueryTab(QWidget):
    def __init__(self, db_connection, parent=None):
        super().__init__(parent)
        self.db = db_connection
        self._init_ui()
        self._connect_signals()
        
    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Toolbar
        toolbar = QHBoxLayout()
        toolbar.setContentsMargins(5, 5, 5, 5)
        
        self.btn_run = QPushButton("运行")
        self.btn_run.setIcon(QIcon.fromTheme("media-playback-start"))
        self.btn_run.setStyleSheet("background-color: #f0f0f0; border: 1px solid #d0d0d0; padding: 4px 10px; border-radius: 3px;")
        self.btn_run.clicked.connect(self.run_sql)
        
        self.btn_stop = QPushButton("停止")
        self.btn_stop.setEnabled(False)
        
        toolbar.addWidget(self.btn_run)
        toolbar.addWidget(self.btn_stop)
        toolbar.addStretch()
        
        layout.addLayout(toolbar)
        
        # Splitter
        splitter = QSplitter(Qt.Vertical)
        
        # Editor
        self.editor = QPlainTextEdit()
        self.editor.setFont(QFont("Consolas", 11))
        self.editor.setStyleSheet("border: 1px solid #e0e0e0; border-top: none;")
        
        # Result
        self.result_table = ResultTable()
        self.result_model = ResultSetModel()
        self.result_table.setModel(self.result_model)
        
        splitter.addWidget(self.editor)
        splitter.addWidget(self.result_table)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)
        
        layout.addWidget(splitter)
        
        # Shortcuts
        QShortcut(QKeySequence("Ctrl+Enter"), self, self.run_sql)

    def _connect_signals(self):
        pass

    def run_sql(self):
        sql = self.editor.toPlainText().strip()
        if not sql: return
        
        self.btn_run.setEnabled(False)
        self.db.execute_query(sql, callback=self._on_result, error_callback=self._on_error)

    def _on_result(self, rows, cols):
        self.result_model.update_data(rows, cols)
        self.btn_run.setEnabled(True)

    def _on_error(self, msg):
        QMessageBox.critical(self, "SQL Error", msg)
        self.btn_run.setEnabled(True)

class DatabaseWidget(QWidget):
    """
    Database Management Module (Navicat-style)
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.storage = DatabaseStorage()
        self.active_connections = {} # conn_id -> DBConnection
        
        self._init_ui()
        self._load_connections()

    def _init_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        splitter = QSplitter(Qt.Horizontal)
        
        # === Left Sidebar ===
        sidebar = QWidget()
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        
        # Toolbar
        toolbar = QHBoxLayout()
        btn_conn = QPushButton("连接")
        btn_conn.setIcon(QIcon.fromTheme("network-server"))
        btn_conn.clicked.connect(self._show_connect_dialog)
        toolbar.addWidget(btn_conn)
        sidebar_layout.addLayout(toolbar)
        
        # Tree
        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.itemDoubleClicked.connect(self._on_item_double_clicked)
        self.tree.itemExpanded.connect(self._on_item_expanded)
        self.tree.setContextMenuPolicy(Qt.CustomContextMenu)
        self.tree.customContextMenuRequested.connect(self._show_context_menu)
        sidebar_layout.addWidget(self.tree)
        
        splitter.addWidget(sidebar)
        
        # === Right Workspace ===
        self.tab_widget = QTabWidget()
        self.tab_widget.setTabsClosable(True)
        self.tab_widget.tabCloseRequested.connect(self._close_tab)
        self.tab_widget.setStyleSheet("""
            QTabWidget::pane { border: 1px solid #e0e0e0; border-left: none; }
            QTabBar::tab { padding: 8px 12px; }
            QTabBar::tab:selected { background: white; border-bottom: 2px solid #0078d4; }
        """)
        
        # Welcome/Empty Tab
        welcome = QLabel("Select a connection or open a query")
        welcome.setAlignment(Qt.AlignCenter)
        self.tab_widget.addTab(welcome, "Start")
        
        splitter.addWidget(self.tab_widget)
        splitter.setStretchFactor(1, 1)
        
        main_layout.addWidget(splitter)

    def _load_connections(self):
        self.tree.clear()
        conns = self.storage.get_connections()
        for c in conns:
            item = QTreeWidgetItem(self.tree, [c["name"]])
            item.setData(0, Qt.UserRole, {"type": "connection", "config": c})
            item.setIcon(0, QIcon.fromTheme("network-server"))
            item.setChildIndicatorPolicy(QTreeWidgetItem.ShowIndicator)

    def _show_connect_dialog(self):
        dlg = ConnectionDialog(self)
        if dlg.exec():
            data = dlg.get_data()
            self.storage.add_connection(**data)
            self._load_connections()

    def _on_item_expanded(self, item):
        data = item.data(0, Qt.UserRole)
        if not data: return
        
        if data["type"] == "connection":
            # Connect if not connected
            self._ensure_connected(item, data["config"])

    def _ensure_connected(self, item, config):
        conn_id = config["id"]
        if conn_id not in self.active_connections:
            db = DBConnection()
            # Connect async-ish (DBConnection handles it)
            db.connected.connect(lambda: self._on_db_connected(item, db))
            db.error_occurred.connect(lambda msg: self._on_db_error(msg))
            db.connect(config["type"], config["host"], config["port"], config["user"], config["password"], config["db_name"])
            self.active_connections[conn_id] = db
        else:
            # Already connected, just refresh if needed or do nothing
            # If item has no children (except dummy), load tables
            if item.childCount() == 0:
                self._load_tables(item, self.active_connections[conn_id])

    def _on_db_error(self, msg):
        QMessageBox.critical(self, "Connection Error", f"Failed to connect:\n{msg}")

    def _on_db_connected(self, item, db):
        item.setIcon(0, QIcon.fromTheme("network-idle")) # Green indicator?
        self._load_tables(item, db)

    def _load_tables(self, item, db):
        item.takeChildren()
        
        # Tables Folder
        tables_item = QTreeWidgetItem(item, ["Tables"])
        tables_item.setIcon(0, QIcon.fromTheme("folder"))
        tables_item.setData(0, Qt.UserRole, {"type": "group", "group_type": "table"})
        
        try:
            tables = db.get_tables()
            for t in tables:
                t_item = QTreeWidgetItem(tables_item, [t])
                t_item.setData(0, Qt.UserRole, {"type": "table", "name": t, "conn_id": item.data(0, Qt.UserRole)["config"]["id"]})
                t_item.setIcon(0, QIcon.fromTheme("x-office-spreadsheet"))
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))
            
        item.setExpanded(True)
        tables_item.setExpanded(True)

    def _on_item_double_clicked(self, item, col):
        data = item.data(0, Qt.UserRole)
        if not data: return
        
        if data["type"] == "table":
            self._open_table_tab(data["name"], data["conn_id"])

    def _open_table_tab(self, table_name, conn_id):
        db = self.active_connections.get(conn_id)
        if not db: return
        
        tab = QueryTab(db)
        tab.editor.setPlainText(f"SELECT * FROM {table_name} LIMIT 1000;")
        tab.run_sql()
        
        self.tab_widget.addTab(tab, f"Table: {table_name}")
        self.tab_widget.setCurrentWidget(tab)

    def _open_new_query(self, conn_id):
        db = self.active_connections.get(conn_id)
        if not db: return
        
        tab = QueryTab(db)
        self.tab_widget.addTab(tab, "New Query")
        self.tab_widget.setCurrentWidget(tab)

    def _show_context_menu(self, pos):
        item = self.tree.itemAt(pos)
        if not item: return
        
        data = item.data(0, Qt.UserRole)
        if not data: return
        
        menu = QMenu()
        
        if data["type"] == "connection":
            action_query = menu.addAction("新建查询")
            action_query.triggered.connect(lambda: self._open_new_query(data["config"]["id"]))
            
            menu.addSeparator()
            action_delete = menu.addAction("删除连接")
            action_delete.triggered.connect(lambda: self._delete_connection(data["config"]["id"]))
            
        elif data["type"] == "table":
            action_open = menu.addAction("打开表")
            action_open.triggered.connect(lambda: self._open_table_tab(data["name"], data["conn_id"]))
            
        menu.exec(self.tree.viewport().mapToGlobal(pos))

    def _delete_connection(self, conn_id):
        if QMessageBox.question(self, "Confirm", "Delete this connection?") == QMessageBox.Yes:
            self.storage.remove_connection(conn_id)
            self._load_connections()

    def _close_tab(self, index):
        self.tab_widget.removeTab(index)
