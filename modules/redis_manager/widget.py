from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QSplitter, 
                               QTreeWidget, QTreeWidgetItem, QLabel, QPushButton, 
                               QLineEdit, QTextEdit, QComboBox, QToolBar, QMessageBox,
                               QDialog, QFormLayout, QSpinBox, QMenu, QStackedWidget)
from PySide6.QtCore import Qt, Signal, Slot, QSize
from PySide6.QtGui import QIcon, QAction, QColor, QFont, QSyntaxHighlighter, QTextCharFormat
import json
from .storage import RedisStorage
from .client import RedisClient

class JsonHighlighter(QSyntaxHighlighter):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.key_format = QTextCharFormat()
        self.key_format.setForeground(QColor("#0451a5")) 
        self.value_format = QTextCharFormat()
        self.value_format.setForeground(QColor("#a31515")) 
        self.number_format = QTextCharFormat()
        self.number_format.setForeground(QColor("#098658")) 

    def highlightBlock(self, text):
        pass # Simplified for now

class ConnectionDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("New Connection")
        layout = QFormLayout(self)
        self.name_edit = QLineEdit("Localhost")
        self.host_edit = QLineEdit("127.0.0.1")
        self.port_spin = QSpinBox()
        self.port_spin.setRange(1, 65535)
        self.port_spin.setValue(6379)
        self.auth_edit = QLineEdit()
        self.auth_edit.setEchoMode(QLineEdit.Password)
        self.user_edit = QLineEdit()
        
        layout.addRow("Name:", self.name_edit)
        layout.addRow("Host:", self.host_edit)
        layout.addRow("Port:", self.port_spin)
        layout.addRow("Username:", self.user_edit)
        layout.addRow("Password:", self.auth_edit)
        
        btn_box = QHBoxLayout()
        btn_test = QPushButton("Test Connection")
        btn_test.clicked.connect(self._test_connection)
        btn_ok = QPushButton("Connect")
        btn_ok.clicked.connect(self.accept)
        btn_cancel = QPushButton("Cancel")
        btn_cancel.clicked.connect(self.reject)
        btn_box.addWidget(btn_test)
        btn_box.addStretch()
        btn_box.addWidget(btn_ok)
        btn_box.addWidget(btn_cancel)
        layout.addRow(btn_box)

    def _test_connection(self):
        data = self.get_data()
        client = RedisClient()
        try:
            client.connect(data["host"], data["port"], data["password"], data["username"])
            QMessageBox.information(self, "Success", "Connection successful!")
        except Exception as e:
            QMessageBox.critical(self, "Connection Failed", f"Failed to connect:\n{str(e)}")
        finally:
            if client.connection:
                client.connection.close()

    def get_data(self):
        return {
            "name": self.name_edit.text(),
            "host": self.host_edit.text(),
            "port": self.port_spin.value(),
            "password": self.auth_edit.text() or None,
            "username": self.user_edit.text() or None
        }

class KeyDetailWidget(QWidget):
    def __init__(self, client, parent=None):
        super().__init__(parent)
        self.client = client
        self.current_key = None
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Top Bar
        top_bar = QHBoxLayout()
        top_bar.setContentsMargins(10, 5, 10, 5)
        
        self.lbl_type = QLabel("STRING")
        self.lbl_type.setStyleSheet("font-weight: bold; color: #0078d4;")
        
        self.edit_key = QLineEdit()
        self.edit_key.setReadOnly(True)
        self.edit_key.setStyleSheet("background: #f3f3f3; border: 1px solid #e0e0e0; padding: 4px;")
        
        self.lbl_ttl = QLabel("TTL: -1")
        
        btn_rename = QPushButton("Rename")
        btn_delete = QPushButton("Delete")
        btn_delete.setStyleSheet("color: #e00000;")
        btn_reload = QPushButton("Reload")
        
        top_bar.addWidget(QLabel("Type:"))
        top_bar.addWidget(self.lbl_type)
        top_bar.addWidget(QLabel("Key:"))
        top_bar.addWidget(self.edit_key)
        top_bar.addWidget(self.lbl_ttl)
        top_bar.addWidget(btn_rename)
        top_bar.addWidget(btn_delete)
        top_bar.addWidget(btn_reload)
        
        layout.addLayout(top_bar)
        
        # View Mode Bar
        view_bar = QHBoxLayout()
        view_bar.setContentsMargins(10, 0, 10, 0)
        view_bar.addWidget(QLabel("View:"))
        self.combo_view = QComboBox()
        self.combo_view.addItems(["Text", "JSON", "Hex"])
        view_bar.addWidget(self.combo_view)
        view_bar.addStretch()
        btn_save = QPushButton("Save Value")
        btn_save.setStyleSheet("background-color: #0078d4; color: white; border-radius: 4px;")
        view_bar.addWidget(btn_save)
        
        layout.addLayout(view_bar)
        
        # Editor
        self.editor = QTextEdit()
        self.editor.setFont(QFont("Consolas", 10))
        self.highlighter = JsonHighlighter(self.editor.document())
        layout.addWidget(self.editor)

    def load_key(self, key):
        self.current_key = key
        self.edit_key.setText(key)
        
        # Async load details
        self.client.execute_async("type", key, callback=self._on_type_loaded)
        self.client.execute_async("ttl", key, callback=self._on_ttl_loaded)
        
        # Determine how to fetch value based on type (simplified, assuming string for now or auto-detect)
        # Ideally we wait for type, but for speed let's try dump or get
        # For now, let's just get type first then value.
        
    def _on_type_loaded(self, type_str):
        self.lbl_type.setText(type_str.upper())
        self._load_value(type_str)
        
    def _on_ttl_loaded(self, ttl):
        self.lbl_ttl.setText(f"TTL: {ttl}")
        
    def _load_value(self, type_str):
        if type_str == "string":
            self.client.execute_async("get", self.current_key, callback=self._on_value_loaded)
        elif type_str == "hash":
            self.client.execute_async("hgetall", self.current_key, callback=self._on_value_loaded_complex)
        elif type_str == "list":
            self.client.execute_async("lrange", self.current_key, 0, -1, callback=self._on_value_loaded_complex)
        elif type_str == "set":
            self.client.execute_async("smembers", self.current_key, callback=self._on_value_loaded_complex)
        elif type_str == "zset":
            self.client.execute_async("zrange", self.current_key, 0, -1, withscores=True, callback=self._on_value_loaded_complex)
        else:
            self.editor.setText(f"Unsupported type: {type_str}")

    def _on_value_loaded(self, value):
        if value is None:
            self.editor.setText("<Null>")
            return
        
        # Try JSON format
        try:
            json_obj = json.loads(value)
            formatted = json.dumps(json_obj, indent=2, ensure_ascii=False)
            self.editor.setText(formatted)
            self.combo_view.setCurrentText("JSON")
        except:
            self.editor.setText(str(value))
            self.combo_view.setCurrentText("Text")

    def _on_value_loaded_complex(self, value):
        # Format complex types as JSON for display
        try:
            formatted = json.dumps(value, indent=2, ensure_ascii=False)
            self.editor.setText(formatted)
            self.combo_view.setCurrentText("JSON")
        except:
            self.editor.setText(str(value))

class RedisManagerWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.storage = RedisStorage()
        self.client = RedisClient()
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
        btn_add = QPushButton("Connect")
        btn_add.clicked.connect(self._show_add_connection)
        toolbar.addWidget(btn_add)
        sidebar_layout.addLayout(toolbar)
        
        # Tree
        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.itemDoubleClicked.connect(self._on_item_double_clicked)
        self.tree.itemExpanded.connect(self._on_item_expanded)
        sidebar_layout.addWidget(self.tree)
        
        splitter.addWidget(sidebar)
        
        # === Right Content ===
        self.right_stack = QStackedWidget()
        
        # Empty State
        empty_lbl = QLabel("Select a key to view details")
        empty_lbl.setAlignment(Qt.AlignCenter)
        self.right_stack.addWidget(empty_lbl)
        
        # Detail Widget
        self.detail_widget = KeyDetailWidget(self.client)
        self.right_stack.addWidget(self.detail_widget)
        
        splitter.addWidget(self.right_stack)
        splitter.setStretchFactor(1, 1)
        
        main_layout.addWidget(splitter)

    def _load_connections(self):
        self.tree.clear()
        conns = self.storage.get_connections()
        for c in conns:
            item = QTreeWidgetItem(self.tree, [c["name"]])
            item.setData(0, Qt.UserRole, {"type": "server", "config": c})
            item.setIcon(0, QIcon.fromTheme("network-server")) # Fallback icon
            item.setChildIndicatorPolicy(QTreeWidgetItem.ShowIndicator)
            
    def _show_add_connection(self):
        dlg = ConnectionDialog(self)
        if dlg.exec():
            data = dlg.get_data()
            self.storage.add_connection(data["name"], data["host"], data["port"], data["password"], data["username"])
            self._load_connections()

    def _on_item_double_clicked(self, item, col):
        data = item.data(0, Qt.UserRole)
        if not data:
            return
            
        if data["type"] == "server":
            self._connect_server(item, data["config"])
        elif data["type"] == "db":
            self._load_keys(item, data["db_index"])
        elif data["type"] == "key":
            self._show_key(data["full_key"])

    def _on_item_expanded(self, item):
        # Lazy load logic could go here
        pass

    def _connect_server(self, item, config):
        try:
            self.client.connect(config["host"], config["port"], config["password"], config["username"])
            # Load DBs
            # Redis typically has 16 DBs. 
            # We can check 'config databases' or just list 0-15
            # Or use 'info keyspace' to see active ones
            self.client.execute_async("info", "keyspace", callback=lambda res: self._on_keyspace_loaded(item, res))
        except Exception as e:
            import traceback
            error_msg = f"{str(e)}\n\n{traceback.format_exc()}"
            QMessageBox.critical(self, "Connection Error", error_msg)

    def _on_keyspace_loaded(self, server_item, info):
        server_item.takeChildren() # Clear existing
        # info is like {'db0': {'keys': 1, ...}, 'db1': ...}
        for i in range(16): # Check standard 16
            key = f"db{i}"
            if key in info:
                count = info[key]['keys']
                db_item = QTreeWidgetItem(server_item, [f"{key} ({count})"])
                db_item.setData(0, Qt.UserRole, {"type": "db", "db_index": i})
                db_item.setIcon(0, QIcon.fromTheme("folder"))
            # else: skip empty DBs to match image style usually, or show all
        server_item.setExpanded(True)

    def _load_keys(self, db_item, db_index):
        self.client.connection.select(db_index)
        # Scan keys
        keys = self.client.scan_keys(count=1000)
        
        db_item.takeChildren()
        
        # Build hierarchy
        # Structure: root -> dict
        tree_data = {}
        
        for key in keys:
            parts = key.split(":")
            current_level = tree_data
            for i, part in enumerate(parts):
                if i == len(parts) - 1: # Leaf
                    current_level[part] = {"_key": key}
                else:
                    if part not in current_level:
                        current_level[part] = {}
                    current_level = current_level[part]
        
        self._build_tree_recursive(db_item, tree_data)
        db_item.setExpanded(True)

    def _build_tree_recursive(self, parent_item, data):
        for name, value in sorted(data.items()):
            item = QTreeWidgetItem(parent_item, [name])
            if "_key" in value:
                # It's a key
                item.setData(0, Qt.UserRole, {"type": "key", "full_key": value["_key"]})
                item.setIcon(0, QIcon.fromTheme("text-x-generic")) # Key icon
            else:
                # It's a folder
                item.setIcon(0, QIcon.fromTheme("folder"))
                # Recurse
                self._build_tree_recursive(item, value)

    def _show_key(self, full_key):
        self.right_stack.setCurrentWidget(self.detail_widget)
        self.detail_widget.load_key(full_key)
