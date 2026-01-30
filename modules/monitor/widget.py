from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                               QInputDialog, QMessageBox, QGroupBox)
from ui.components.live_plot import LivePlotWidget
from .collector import SystemCollector

class MonitorWidget(QWidget):
    """
    服务器监控主面板
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.collector = SystemCollector()
        self._init_ui()
        self._connect_signals()
        
    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        
        # 1. 顶部控制栏
        control_layout = QHBoxLayout()
        self.btn_connect = QPushButton("连接服务器")
        self.btn_connect.setFixedWidth(120)
        self.btn_connect.clicked.connect(self._on_connect_clicked)
        
        self.btn_stop = QPushButton("停止监控")
        self.btn_stop.setFixedWidth(120)
        self.btn_stop.setEnabled(False)
        self.btn_stop.clicked.connect(self._on_stop_clicked)
        
        control_layout.addWidget(self.btn_connect)
        control_layout.addWidget(self.btn_stop)
        control_layout.addStretch()
        
        main_layout.addLayout(control_layout)
        
        # 2. 图表区域
        # CPU 图表
        self.cpu_plot = LivePlotWidget("CPU 使用率 (%)", "Percent")
        self.cpu_plot.add_curve("CPU", "#d32f2f", width=2) # 红色
        
        # 内存图表
        self.mem_plot = LivePlotWidget("内存 使用率 (%)", "Percent")
        self.mem_plot.add_curve("Memory", "#388e3c", width=2) # 绿色
        
        # 网络图表
        self.net_plot = LivePlotWidget("网络流量 (KB/s)", "KB/s")
        self.net_plot.add_curve("RX (In)", "#1976d2", width=2) # 蓝色
        self.net_plot.add_curve("TX (Out)", "#7b1fa2", width=2) # 紫色
        
        main_layout.addWidget(self.cpu_plot)
        main_layout.addWidget(self.mem_plot)
        main_layout.addWidget(self.net_plot)

    def _connect_signals(self):
        self.collector.stats_received.connect(self._update_charts)
        self.collector.error_occurred.connect(self._on_error)

    def _on_connect_clicked(self):
        # 临时交互
        host, ok = QInputDialog.getText(self, "连接监控", "请输入主机 IP:")
        if ok and host:
            user, ok = QInputDialog.getText(self, "连接监控", "用户名:", text="root")
            if ok and user:
                pwd, ok = QInputDialog.getText(self, "连接监控", "密码:", mode=QInputDialog.Password)
                if ok:
                    self.collector.start(host, 22, user, pwd)
                    self.btn_connect.setEnabled(False)
                    self.btn_stop.setEnabled(True)

    def _on_stop_clicked(self):
        self.collector.stop()
        self.btn_connect.setEnabled(True)
        self.btn_stop.setEnabled(False)

    def _update_charts(self, cpu, mem, net_in, net_out):
        self.cpu_plot.update_data({"CPU": cpu})
        self.mem_plot.update_data({"Memory": mem})
        self.net_plot.update_data({"RX (In)": net_in, "TX (Out)": net_out})

    def _on_error(self, msg):
        self._on_stop_clicked()
        QMessageBox.warning(self, "监控错误", f"采集失败: {msg}")

    def closeEvent(self, event):
        self.collector.stop()
        super().closeEvent(event)
