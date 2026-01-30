from PySide6.QtCore import QAbstractTableModel, Qt, QModelIndex
from PySide6.QtGui import QColor, QBrush, QFont
from PySide6.QtWidgets import QTableView, QHeaderView
# Fix import path: loader/parser are in modules.log_viewer
from modules.log_viewer.loader import LogLoader
from modules.log_viewer.parser import LogParser

class SmartTableModel(QAbstractTableModel):
    """
    虚拟数据模型
    只在界面请求显示时才从 mmap 读取数据。
    """
    def __init__(self, loader: LogLoader):
        super().__init__()
        self.loader = loader
        self.font = QFont("Consolas", 10)
        
        # 颜色配置 (Light Theme)
        self.colors = {
            "INFO": QColor("#008000"),   # Green
            "DEBUG": QColor("#0000ff"),  # Blue
            "WARN": QColor("#b08800"),   # Dark Yellow
            "ERROR": QColor("#c80000"),  # Red
            "FATAL": QColor("#c80000"),
            "STACK": QColor("#666666"),  # Gray
            "NORMAL": QColor("#333333")  # Black
        }

    def rowCount(self, parent=QModelIndex()):
        return self.loader.get_line_count()

    def columnCount(self, parent=QModelIndex()):
        return 2 # 行号, 内容

    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid():
            return None
            
        row = index.row()
        col = index.column()

        # 读取原始数据
        if role == Qt.DisplayRole or role == Qt.ForegroundRole:
            line_bytes = self.loader.get_line(row)
            parsed = LogParser.parse_line(line_bytes)

            if role == Qt.DisplayRole:
                if col == 0:
                    return str(row + 1)
                elif col == 1:
                    return parsed["text"]
            
            elif role == Qt.ForegroundRole:
                # 根据级别设置文字颜色
                return self.colors.get(parsed["level"], self.colors["NORMAL"])
        
        elif role == Qt.FontRole:
            return self.font

        return None

    def headerData(self, section, orientation, role=Qt.DisplayRole):
        if role == Qt.DisplayRole and orientation == Qt.Horizontal:
            if section == 0: return "#"
            if section == 1: return "Content"
        return None

    def refresh(self):
        """通知视图刷新"""
        self.beginResetModel()
        self.endResetModel()

class SmartTable(QTableView):
    """
    高性能日志表格
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # 性能优化设置
        self.setShowGrid(False)
        self.verticalHeader().setVisible(False)
        self.setSelectionBehavior(QTableView.SelectRows)
        self.setAlternatingRowColors(True)
        
        # 自动调整列宽
        self.horizontalHeader().setStretchLastSection(True)
        self.horizontalHeader().resizeSection(0, 60) # 行号列宽
        
        # 样式微调 (移至全局 QSS 或使用 UI3.md 变量)
        # 暂时在这里覆盖以确保生效，因为 global QSS 可能主要针对 QTableWidget
        self.setStyleSheet("""
            QTableView {
                background-color: #ffffff;
                color: #333333;
                selection-background-color: #e0e0e0;
                border: none;
                gridline-color: #e0e0e0;
            }
            QTableView::item:selected {
                background-color: #2d313a;
            }
        """)

    def set_loader(self, loader):
        self.model = SmartTableModel(loader)
        self.setModel(self.model)
