import pyqtgraph as pg
from PySide6.QtWidgets import QWidget, QVBoxLayout
from PySide6.QtCore import Qt

class LivePlotWidget(QWidget):
    """
    实时折线图组件
    封装 PyQtGraph，用于显示 CPU/内存/网络等实时数据。
    """
    def __init__(self, title="", y_label="", max_points=60, parent=None):
        super().__init__(parent)
        self.max_points = max_points
        self.data_buffer = {} # key: curve_name, value: list[float]
        self.curves = {}      # key: curve_name, value: PlotDataItem
        
        # 初始化布局
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # 配置 PyQtGraph 全局选项
        pg.setConfigOption('background', '#ffffff')
        pg.setConfigOption('foreground', '#333333')
        pg.setConfigOptions(antialias=True)
        
        # 创建 PlotWidget
        self.plot_widget = pg.PlotWidget(title=title)
        self.plot_widget.showGrid(x=True, y=True, alpha=0.3)
        self.plot_widget.setLabel('left', y_label)
        self.plot_widget.setMouseEnabled(x=False, y=False) # 禁用鼠标拖动
        
        layout.addWidget(self.plot_widget)

    def add_curve(self, name, color, width=2):
        """添加一条曲线"""
        pen = pg.mkPen(color=color, width=width)
        self.curves[name] = self.plot_widget.plot(name=name, pen=pen)
        self.data_buffer[name] = [0.0] * self.max_points

    def update_data(self, data_map: dict):
        """
        更新数据
        :param data_map: {curve_name: new_value}
        """
        for name, value in data_map.items():
            if name in self.data_buffer:
                # 滚动更新数据
                self.data_buffer[name].pop(0)
                self.data_buffer[name].append(float(value))
                
                # 更新曲线
                self.curves[name].setData(self.data_buffer[name])
