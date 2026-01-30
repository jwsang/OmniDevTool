
from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QListWidget, QStackedWidget, 
                               QLabel, QLineEdit, QTreeWidget, QTreeWidgetItem, QFrame, 
                               QScrollArea, QGridLayout, QPushButton, QSplitter, QTreeWidgetItemIterator)
from PySide6.QtCore import Qt, QSize, Signal
from PySide6.QtGui import QIcon, QFont, QColor

from .json_tool import JsonTool
from .base64_tool import Base64Tool
from .timestamp_tool import TimestampTool
from .tools import UuidTool, UrlTool, HashTool, LoremIpsumTool

class ToolMeta:
    def __init__(self, id, name, desc, icon_name, category, widget_factory):
        self.id = id
        self.name = name
        self.description = desc
        self.icon_name = icon_name
        self.category = category
        self.widget_factory = widget_factory
        self.instance = None

    def get_widget(self):
        if not self.instance:
            self.instance = self.widget_factory()
        return self.instance

class ToolCard(QFrame):
    clicked = Signal(str) # tool_id

    def __init__(self, tool_meta: ToolMeta):
        super().__init__()
        self.tool_id = tool_meta.id
        self.setCursor(Qt.PointingHandCursor)
        self.setFrameShape(QFrame.StyledPanel)
        self.setFrameShadow(QFrame.Raised)
        self.setFixedHeight(140)
        self.setStyleSheet("""
            ToolCard {
                background-color: #ffffff;
                border: 1px solid #e0e0e0;
                border-radius: 8px;
            }
            ToolCard:hover {
                border: 1px solid #0078d4;
                background-color: #f8f9fa;
            }
        """)

        layout = QVBoxLayout(self)
        
        # Icon (Placeholder using text/emoji if no icon available)
        icon_label = QLabel()
        # Simple mapping for demo
        icon_map = {
            "json": "{}", 
            "base64": "64", 
            "time": "🕒", 
            "uuid": "ID", 
            "url": "🔗", 
            "html": "</>",
            "hash": "#", 
            "text": "Aa"
        }
        icon_text = icon_map.get(tool_meta.icon_name, "🔧")
        icon_label.setText(icon_text)
        icon_label.setFont(QFont("Segoe UI", 24))
        icon_label.setAlignment(Qt.AlignLeft)
        
        title = QLabel(tool_meta.name)
        title.setFont(QFont("Segoe UI", 11, QFont.Bold))
        title.setStyleSheet("color: #333333;")
        
        desc = QLabel(tool_meta.description)
        desc.setFont(QFont("Segoe UI", 9))
        desc.setStyleSheet("color: #666666;")
        desc.setWordWrap(True)
        desc.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        
        layout.addWidget(icon_label)
        layout.addWidget(title)
        layout.addWidget(desc)
        layout.addStretch()

    def mousePressEvent(self, event):
        self.clicked.emit(self.tool_id)
        super().mousePressEvent(event)

class DashboardWidget(QWidget):
    tool_selected = Signal(str)

    def __init__(self, tools):
        super().__init__()
        self.tools = tools
        self._init_ui()

    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        title = QLabel("所有工具")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        title.setStyleSheet("color: #333333; margin-bottom: 10px;")
        main_layout.addWidget(title)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("background: transparent;")
        
        content_widget = QWidget()
        content_widget.setStyleSheet("background: transparent;")
        self.grid_layout = QGridLayout(content_widget)
        self.grid_layout.setSpacing(15)
        
        # Populate Grid
        cols = 4
        for i, tool in enumerate(self.tools):
            card = ToolCard(tool)
            card.clicked.connect(self.tool_selected.emit)
            row = i // cols
            col = i % cols
            self.grid_layout.addWidget(card, row, col)

        # Push everything to top-left
        self.grid_layout.setRowStretch(self.grid_layout.rowCount(), 1)
        self.grid_layout.setColumnStretch(cols, 1)

        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)

class DevToysWidget(QWidget):
    """
    DevToys 主界面 (仿 Microsoft DevToys)
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.tools = self._register_tools()
        self._init_ui()

    def _register_tools(self):
        return [
            ToolMeta("json_fmt", "JSON 格式化工具", "格式化或压缩 JSON 字符串数据", "json", "格式化", JsonTool),
            ToolMeta("base64_text", "Base64 文本编解码", "编码和解码 Base64 文本数据", "base64", "编码/解码", Base64Tool),
            ToolMeta("url_enc", "URL 编码/解码", "将所有适用的字符编码或解码为对应的URL格式", "url", "编码/解码", UrlTool),
            ToolMeta("hash_gen", "哈希散列生成器", "从文本数据计算 MD5, SHA1, SHA256 等哈希值", "hash", "生成", HashTool),
            ToolMeta("uuid_gen", "UUID 生成器", "生成通用唯一识别码 (UUID)", "uuid", "生成", UuidTool),
            ToolMeta("timestamp", "Unix 时间戳转换", "转换 Unix 时间戳与日期时间", "time", "转换", TimestampTool),
            ToolMeta("lorem", "乱数假文生成器", "生成 Lorem Ipsum 占位文本", "text", "生成", LoremIpsumTool),
            # Placeholders for future tools seen in image
            ToolMeta("jwt", "JWT 解码器", "解码 JWT 头部、载荷和签名 (Coming Soon)", "json", "编码/解码", QWidget),
            ToolMeta("cron", "Cron 表达式解析器", "解析 Cron 表达式以获取预定日期 (Coming Soon)", "time", "格式化", QWidget),
        ]

    def _init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # 1. Sidebar
        sidebar = QWidget()
        sidebar.setFixedWidth(260)
        sidebar.setStyleSheet("background-color: #f3f3f3; border-right: 1px solid #e0e0e0;")
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 10, 0, 10)
        
        # Search
        self.search_bar = QLineEdit()
        self.search_bar.setPlaceholderText("搜索您想要使用的工具名称")
        self.search_bar.setStyleSheet("""
            QLineEdit {
                border: 1px solid #d0d0d0;
                border-radius: 4px;
                padding: 6px;
                background: #ffffff;
                margin: 10px;
            }
        """)
        self.search_bar.textChanged.connect(self._filter_tools)
        sidebar_layout.addWidget(self.search_bar)
        
        # Tree Navigation
        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.setIndentation(15)
        self.tree.setStyleSheet("""
            QTreeWidget {
                background: transparent;
                border: none;
                font-size: 14px;
            }
            QTreeWidget::item {
                padding: 6px;
                border-radius: 4px;
                margin: 1px 8px;
            }
            QTreeWidget::item:hover {
                background: #e0e0e0;
            }
            QTreeWidget::item:selected {
                background: #e0e0e0;
                color: #000000;
            }
        """)
        self.tree.itemClicked.connect(self._on_tree_click)
        sidebar_layout.addWidget(self.tree)
        
        # Settings (Bottom)
        btn_settings = QPushButton(" 设置")
        # btn_settings.setIcon(QIcon.fromTheme("preferences-system"))
        btn_settings.setStyleSheet("""
            QPushButton {
                text-align: left;
                border: none;
                padding: 10px 15px;
                background: transparent;
                font-size: 14px;
            }
            QPushButton:hover {
                background: #e0e0e0;
            }
        """)
        sidebar_layout.addWidget(btn_settings)

        # 2. Main Content
        self.content_stack = QStackedWidget()
        self.content_stack.setStyleSheet("background-color: #ffffff;")
        
        # Dashboard (Page 0)
        self.dashboard = DashboardWidget(self.tools)
        self.dashboard.tool_selected.connect(self._switch_to_tool)
        self.content_stack.addWidget(self.dashboard)
        
        # Tool Pages (Created on demand or pre-created)
        # We'll map tool_id to stack index
        self.tool_indices = {}
        
        layout.addWidget(sidebar)
        layout.addWidget(self.content_stack)

        self._populate_tree()

    def _populate_tree(self):
        self.tree.clear()
        
        # All Tools Item
        self.all_tools_item = QTreeWidgetItem(self.tree, ["所有工具"])
        self.all_tools_item.setIcon(0, QIcon.fromTheme("applications-other")) # Fallback
        self.all_tools_item.setData(0, Qt.UserRole, "dashboard")
        
        # Categories
        categories = {}
        for tool in self.tools:
            if tool.category not in categories:
                cat_item = QTreeWidgetItem(self.tree, [tool.category + "类型工具"])
                cat_item.setExpanded(True)
                categories[tool.category] = cat_item
            
            tool_item = QTreeWidgetItem(categories[tool.category], [tool.name])
            tool_item.setData(0, Qt.UserRole, tool.id)
            
        self.tree.setCurrentItem(self.all_tools_item)

    def _on_tree_click(self, item, col):
        data = item.data(0, Qt.UserRole)
        if data == "dashboard":
            self.content_stack.setCurrentIndex(0)
        elif data in [t.id for t in self.tools]:
            self._switch_to_tool(data)
        else:
            # Maybe a category click, expand/collapse?
            pass

    def _switch_to_tool(self, tool_id):
        # Find tool meta
        tool = next((t for t in self.tools if t.id == tool_id), None)
        if not tool: return
        
        # Check if already in stack
        if tool_id in self.tool_indices:
            self.content_stack.setCurrentIndex(self.tool_indices[tool_id])
        else:
            # Create widget
            w = tool.get_widget()
            idx = self.content_stack.addWidget(w)
            self.tool_indices[tool_id] = idx
            self.content_stack.setCurrentIndex(idx)
            
        # Select in tree
        # Find the item with this tool_id
        # Simple traversal
        iterator = QTreeWidgetItemIterator(self.tree)
        while iterator.value():
            item = iterator.value()
            if item.data(0, Qt.UserRole) == tool_id:
                self.tree.setCurrentItem(item)
                break
            iterator += 1

    def _filter_tools(self, text):
        # Simple filter for tree items
        text = text.lower()
        
        # If text is empty, show all
        if not text:
            for i in range(self.tree.topLevelItemCount()):
                self.tree.topLevelItem(i).setHidden(False)
            return

        # Hide everything first
        # Logic: If a child matches, show parent.
        # This is a bit complex for QTreeWidget without recursion
        # Simplified:
        # Just filter leaf nodes?
        
        iterator = QTreeWidgetItemIterator(self.tree)
        while iterator.value():
            item = iterator.value()
            if item.childCount() == 0: # Leaf
                name = item.text(0).lower()
                match = text in name
                item.setHidden(not match)
                
                # If match, ensure parent is visible
                if match and item.parent():
                    item.parent().setHidden(False)
                    item.parent().setExpanded(True)
            else:
                # Group item, initially hide, will be shown if child matches
                # But wait, if I hide parent, children are hidden?
                # Usually yes.
                # So we should iterate bottom up? Or check all children.
                pass
        
        # Correct approach:
        # 1. Iterate all top level items (Categories)
        for i in range(self.tree.topLevelItemCount()):
            cat_item = self.tree.topLevelItem(i)
            if cat_item == self.all_tools_item:
                continue
                
            has_visible_child = False
            for j in range(cat_item.childCount()):
                child = cat_item.child(j)
                name = child.text(0).lower()
                match = text in name
                child.setHidden(not match)
                if match:
                    has_visible_child = True
            
            cat_item.setHidden(not has_visible_child)
            if has_visible_child:
                cat_item.setExpanded(True)


