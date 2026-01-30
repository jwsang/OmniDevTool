from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QScrollArea, QFrame, QGridLayout, QPushButton)
from PySide6.QtCore import Qt, Signal, QSize
from PySide6.QtGui import QIcon, QCursor

class ToolCard(QFrame):
    """
    Dashboard Tool Card
    Displays an icon, title, and description. clickable.
    """
    clicked = Signal(str) # Emits tool_id

    def __init__(self, tool_id, title, description, icon_path, parent=None):
        super().__init__(parent)
        self.tool_id = tool_id
        self.setObjectName("tool_card")
        self.setCursor(QCursor(Qt.PointingHandCursor))
        self.setFixedSize(280, 140)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Header (Icon + Title)
        header_layout = QHBoxLayout()
        
        self.icon_label = QLabel()
        self.icon_label.setPixmap(QIcon(icon_path).pixmap(32, 32))
        self.icon_label.setFixedSize(32, 32)
        
        self.title_label = QLabel(title)
        self.title_label.setObjectName("card_title")
        self.title_label.setWordWrap(True)
        
        header_layout.addWidget(self.icon_label)
        header_layout.addWidget(self.title_label)
        header_layout.addStretch()
        
        layout.addLayout(header_layout)
        
        # Description
        self.desc_label = QLabel(description)
        self.desc_label.setObjectName("card_desc")
        self.desc_label.setWordWrap(True)
        self.desc_label.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        
        layout.addWidget(self.desc_label)
        layout.addStretch()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self.tool_id)
        super().mousePressEvent(event)

class HomeWidget(QWidget):
    """
    Home Page (Dashboard)
    Grid view of all available tools.
    """
    tool_selected = Signal(str) # Emits tool_id when a card is clicked

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()

    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Title Header
        header = QWidget()
        header.setObjectName("home_header")
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(30, 30, 30, 10)
        
        lbl_title = QLabel("所有工具")
        lbl_title.setObjectName("home_title")
        header_layout.addWidget(lbl_title)
        
        lbl_subtitle = QLabel("选择一个工具开始工作")
        lbl_subtitle.setObjectName("home_subtitle")
        header_layout.addWidget(lbl_subtitle)
        
        main_layout.addWidget(header)
        
        # Scroll Area for Grid
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setObjectName("home_scroll")
        
        self.container = QWidget()
        self.container.setObjectName("home_container")
        self.grid_layout = QGridLayout(self.container)
        self.grid_layout.setContentsMargins(30, 10, 30, 30)
        self.grid_layout.setSpacing(20)
        self.grid_layout.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        
        scroll.setWidget(self.container)
        main_layout.addWidget(scroll)
        
        # Keep track of items to reflow if needed (simple grid for now)
        self.cards = []

    def set_tools(self, tools_data):
        """
        Populate the grid
        tools_data: list of dict {'id': str, 'title': str, 'desc': str, 'icon': str}
        """
        # Clear existing
        for i in reversed(range(self.grid_layout.count())): 
            self.grid_layout.itemAt(i).widget().setParent(None)
        self.cards.clear()
        
        # Add new cards
        row, col = 0, 0
        max_cols = 4 # Responsive logic can be added later
        
        for tool in tools_data:
            card = ToolCard(tool['id'], tool['title'], tool['desc'], tool['icon'])
            card.clicked.connect(self.tool_selected.emit)
            self.grid_layout.addWidget(card, row, col)
            self.cards.append(card)
            
            col += 1
            if col >= max_cols:
                col = 0
                row += 1
