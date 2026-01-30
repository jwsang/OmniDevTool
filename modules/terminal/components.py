from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTreeWidget, QTreeWidgetItem, 
                               QLabel, QLineEdit, QPushButton, QMenu, QTabWidget, QSplitter,
                               QDialog, QFormLayout, QSpinBox, QComboBox)
from PySide6.QtCore import Qt, Signal, QSize
from PySide6.QtGui import QIcon, QAction
from datetime import datetime
import os

class SessionDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("新建 SSH 会话")
        self.resize(300, 200)
        
        layout = QFormLayout(self)
        
        self.name_edit = QLineEdit("New Session")
        self.host_edit = QLineEdit("127.0.0.1")
        self.port_spin = QSpinBox()
        self.port_spin.setRange(1, 65535)
        self.port_spin.setValue(22)
        self.user_edit = QLineEdit("root")
        
        layout.addRow("名称:", self.name_edit)
        layout.addRow("主机:", self.host_edit)
        layout.addRow("端口:", self.port_spin)
        layout.addRow("用户名:", self.user_edit)
        
        btn_box = QHBoxLayout()
        btn_ok = QPushButton("确定")
        btn_ok.clicked.connect(self.accept)
        btn_cancel = QPushButton("取消")
        btn_cancel.clicked.connect(self.reject)
        
        btn_box.addWidget(btn_ok)
        btn_box.addWidget(btn_cancel)
        layout.addRow(btn_box)

    def get_data(self):
        return {
            "name": self.name_edit.text(),
            "host": self.host_edit.text(),
            "port": self.port_spin.value(),
            "user": self.user_edit.text(),
            "type": "ssh"
        }

class SessionTree(QWidget):
    """
    会话管理侧边栏
    """
    session_selected = Signal(dict) # {host, port, user, ...}

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()
        self._load_mock_data()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # 搜索框
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("搜索会话...")
        layout.addWidget(self.search_box)
        
        # 树形列表
        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.itemDoubleClicked.connect(self._on_item_double_clicked)
        layout.addWidget(self.tree)
        
        # 底部工具栏
        toolbar = QHBoxLayout()
        self.btn_add = QPushButton("+")
        self.btn_add.setToolTip("新建会话")
        self.btn_add.clicked.connect(self._show_add_dialog)
        self.btn_folder = QPushButton("📁")
        self.btn_folder.setToolTip("新建文件夹")
        toolbar.addWidget(self.btn_add)
        toolbar.addWidget(self.btn_folder)
        toolbar.addStretch()
        
        layout.addLayout(toolbar)

    def _show_add_dialog(self):
        dlg = SessionDialog(self)
        if dlg.exec():
            data = dlg.get_data()
            self._add_session_item(data)

    def _add_session_item(self, data):
        # Find or create root
        root = self.tree.topLevelItem(0)
        if not root:
            root = QTreeWidgetItem(self.tree, ["默认会话"])
            root.setExpanded(True)
        
        item = QTreeWidgetItem(root, [f"☁️ {data['name']}"])
        item.setData(0, Qt.UserRole, data)
        root.setExpanded(True)

    def _load_mock_data(self):
        root = QTreeWidgetItem(self.tree, ["默认会话"])
        root.setExpanded(True)
        
        # 模拟数据
        sessions = [
            {"name": "Local Shell", "type": "local", "icon": "💻"},
            {"name": "Dev Server (192.168.1.10)", "type": "ssh", "host": "192.168.1.10", "port": 22, "user": "root", "icon": "☁️"},
            {"name": "Prod DB (10.0.0.5)", "type": "ssh", "host": "10.0.0.5", "port": 22, "user": "admin", "icon": "🛢️"}
        ]
        
        for s in sessions:
            item = QTreeWidgetItem(root, [f"{s.get('icon', '')} {s['name']}"])
            item.setData(0, Qt.UserRole, s)

    def _on_item_double_clicked(self, item, column):
        data = item.data(0, Qt.UserRole)
        if data:
            self.session_selected.emit(data)

class FileExplorer(QWidget):
    """
    文件资源管理器 (支持本地和 SFTP)
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.sftp = None
        self.current_path = "/"
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # 路径栏
        path_layout = QHBoxLayout()
        self.path_edit = QLineEdit()
        self.path_edit.returnPressed.connect(self._on_path_entered)
        self.btn_go = QPushButton("Go")
        self.btn_go.clicked.connect(self._on_path_entered)
        
        path_layout.addWidget(self.path_edit)
        path_layout.addWidget(self.btn_go)
        layout.addLayout(path_layout)
        
        # 文件树
        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["名称", "大小", "修改时间"])
        self.tree.setColumnWidth(0, 150)
        self.tree.itemDoubleClicked.connect(self._on_item_double_clicked)
        layout.addWidget(self.tree)

    def set_sftp(self, sftp):
        """设置 SFTP 客户端"""
        self.sftp = sftp
        if self.sftp:
            self.refresh("/")
        else:
            self.tree.clear()
            self.path_edit.setText("未连接")

    def refresh(self, path=None):
        if not self.sftp:
            return
            
        if path:
            self.current_path = path
            
        self.path_edit.setText(self.current_path)
        self.tree.clear()
        
        try:
            # 添加 ".."
            if self.current_path != "/":
                parent_item = QTreeWidgetItem(self.tree, ["..", "", ""])
                parent_item.setData(0, Qt.UserRole, "parent")
            
            files = self.sftp.listdir_attr(self.current_path)
            # 排序：文件夹在前
            files.sort(key=lambda x: (not x.st_mode & 0o40000, x.filename))
            
            for attr in files:
                is_dir = attr.st_mode & 0o40000
                icon = "📁" if is_dir else "📄"
                size = f"{attr.st_size/1024:.1f} KB" if not is_dir else ""
                mtime = datetime.fromtimestamp(attr.st_mtime).strftime("%Y-%m-%d %H:%M")
                
                item = QTreeWidgetItem(self.tree, [f"{icon} {attr.filename}", size, mtime])
                item.setData(0, Qt.UserRole, {
                    "filename": attr.filename,
                    "is_dir": is_dir,
                    "path": f"{self.current_path.rstrip('/')}/{attr.filename}"
                })
                
        except Exception as e:
            print(f"SFTP Error: {e}")

    def _on_item_double_clicked(self, item, column):
        data = item.data(0, Qt.UserRole)
        if data == "parent":
            parent_path = os.path.dirname(self.current_path.rstrip('/'))
            self.refresh(parent_path or "/")
        elif data and data["is_dir"]:
            self.refresh(data["path"])
        # TODO: Handle file opening

    def _on_path_entered(self):
        self.refresh(self.path_edit.text())
