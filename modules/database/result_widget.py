from PySide6.QtCore import QAbstractTableModel, Qt
from PySide6.QtWidgets import QTableView, QHeaderView

class ResultSetModel(QAbstractTableModel):
    """
    数据库结果集模型
    """
    def __init__(self, rows=None, columns=None):
        super().__init__()
        self.rows = rows or []
        self.columns = columns or []

    def update_data(self, rows, columns):
        self.beginResetModel()
        self.rows = rows
        self.columns = columns
        self.endResetModel()

    def rowCount(self, parent=None):
        return len(self.rows)

    def columnCount(self, parent=None):
        return len(self.columns)

    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid():
            return None
            
        if role == Qt.DisplayRole:
            val = self.rows[index.row()][index.column()]
            return str(val)
        
        return None

    def headerData(self, section, orientation, role=Qt.DisplayRole):
        if role == Qt.DisplayRole and orientation == Qt.Horizontal:
            if section < len(self.columns):
                return self.columns[section]
        return None

class ResultTable(QTableView):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAlternatingRowColors(True)
        # Update colors to match UI3.md (Light)
        self.setStyleSheet("""
            QTableView {
                background-color: #ffffff;
                color: #333333;
                alternate-background-color: #f9f9f9;
                border: none;
                gridline-color: #e0e0e0;
            }
            QHeaderView::section {
                background-color: #f3f3f3;
                color: #333333;
                padding: 4px;
                border: 1px solid #e0e0e0;
            }
        """)
