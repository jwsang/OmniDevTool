import time
from datetime import datetime
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, 
                               QPushButton, QLabel, QGroupBox, QGridLayout)
from PySide6.QtCore import QTimer

class TimestampTool(QWidget):
    """
    时间戳转换工具
    """
    def __init__(self):
        super().__init__()
        self._init_ui()
        
        # 实时更新当前时间
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_now)
        self.timer.start(1000)
        self._update_now()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        
        # 1. 当前时间显示
        self.lbl_now = QLabel("当前时间: ...")
        self.lbl_now.setStyleSheet("font-size: 16px; font-weight: bold; color: #0078d4;")
        layout.addWidget(self.lbl_now)
        
        layout.addSpacing(20)
        
        # 2. 时间戳 -> 日期
        group1 = QGroupBox("时间戳 转 日期时间")
        grid1 = QGridLayout(group1)
        
        self.txt_ts_in = QLineEdit()
        self.txt_ts_in.setPlaceholderText("Unix Timestamp (Seconds)")
        self.btn_ts_to_date = QPushButton("转换 →")
        self.btn_ts_to_date.clicked.connect(self._ts_to_date)
        self.txt_date_out = QLineEdit()
        self.txt_date_out.setReadOnly(True)
        
        grid1.addWidget(QLabel("时间戳:"), 0, 0)
        grid1.addWidget(self.txt_ts_in, 0, 1)
        grid1.addWidget(self.btn_ts_to_date, 0, 2)
        grid1.addWidget(self.txt_date_out, 0, 3)
        
        layout.addWidget(group1)
        
        # 3. 日期 -> 时间戳
        group2 = QGroupBox("日期时间 转 时间戳")
        grid2 = QGridLayout(group2)
        
        self.txt_date_in = QLineEdit()
        self.txt_date_in.setPlaceholderText("YYYY-MM-DD HH:MM:SS")
        self.txt_date_in.setText(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        self.btn_date_to_ts = QPushButton("转换 →")
        self.btn_date_to_ts.clicked.connect(self._date_to_ts)
        self.txt_ts_out = QLineEdit()
        self.txt_ts_out.setReadOnly(True)
        
        grid2.addWidget(QLabel("时间:"), 0, 0)
        grid2.addWidget(self.txt_date_in, 0, 1)
        grid2.addWidget(self.btn_date_to_ts, 0, 2)
        grid2.addWidget(self.txt_ts_out, 0, 3)
        
        layout.addWidget(group2)
        layout.addStretch()

    def _update_now(self):
        now = int(time.time())
        dt = datetime.fromtimestamp(now).strftime("%Y-%m-%d %H:%M:%S")
        self.lbl_now.setText(f"当前时间: {now}  |  {dt}")

    def _ts_to_date(self):
        try:
            ts = float(self.txt_ts_in.text().strip())
            # 兼容毫秒
            if ts > 10000000000:
                ts = ts / 1000.0
            dt = datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S")
            self.txt_date_out.setText(dt)
        except:
            self.txt_date_out.setText("Invalid Timestamp")

    def _date_to_ts(self):
        try:
            dt_str = self.txt_date_in.text().strip()
            dt = datetime.strptime(dt_str, "%Y-%m-%d %H:%M:%S")
            ts = int(dt.timestamp())
            self.txt_ts_out.setText(str(ts))
        except:
            self.txt_ts_out.setText("Invalid Format")
