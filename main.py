import sys
import os
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon
from ui.main_window import MainWindow

def main():
    """
    程序入口
    """
    # 1. 创建 QApplication 实例
    app = QApplication(sys.argv)
    
    # 设置应用图标
    icon_path = os.path.join(os.path.dirname(__file__), "resources", "icons", "logo.svg")
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))
    
    # 2. 加载全局样式表
    try:
        style_path = os.path.join(os.path.dirname(__file__), "ui", "stylesheet.qss")
        with open(style_path, "r", encoding="utf-8") as f:
            app.setStyleSheet(f.read())
    except Exception as e:
        print(f"加载样式表失败: {e}")

    # 3. 创建并显示主窗口
    window = MainWindow()
    window.show()

    # 4. 进入事件循环
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
