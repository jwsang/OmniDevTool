from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                               QListWidget, QListWidgetItem, QTabWidget, QLabel, QStatusBar,
                               QTreeWidget, QTreeWidgetItem, QLineEdit)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon, QAction
from core.config import config_manager
from core.event_bus import event_bus
from ui.home_widget import HomeWidget

class MainWindow(QMainWindow):
    """
    主窗口
    包含侧边栏导航和右侧的内容区域。
    """
    def __init__(self):
        super().__init__()
        
        self.setWindowTitle("OmniDevTool - 全能开发者终端")
        
        # 加载上次保存的窗口大小
        size = config_manager.get("window_size", [1200, 800])
        self.resize(size[0], size[1])

        # 初始化 UI
        self._init_ui()
        
        # 连接信号
        event_bus.status_message.connect(self.show_status_message)

    def _init_ui(self):
        """构建界面布局"""
        # 主容器
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        self.central_widget = central_widget
        self.central_widget.setObjectName("central_widget")
        
        # 水平布局: 左侧导航 + 右侧内容
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # 1. 左侧导航栏 (Sidebar Container)
        sidebar_container = QWidget()
        sidebar_container.setObjectName("nav_sidebar")
        sidebar_container.setFixedWidth(250)
        
        sidebar_layout = QVBoxLayout(sidebar_container)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)
        
        # 1.1 搜索框
        self.search_box = QLineEdit()
        self.search_box.setObjectName("nav_search")
        self.search_box.setPlaceholderText("搜索您想要使用的工具名称...")
        self.search_box.textChanged.connect(self._filter_sidebar)
        sidebar_layout.addWidget(self.search_box)
        
        # 1.2 树形菜单 (Tree Widget)
        self.sidebar = QTreeWidget()
        self.sidebar.setObjectName("nav_tree")
        self.sidebar.setHeaderHidden(True)
        self.sidebar.setIndentation(15)
        self.sidebar.itemClicked.connect(self._on_sidebar_item_clicked)
        
        sidebar_layout.addWidget(self.sidebar)
        
        # Populate Sidebar
        self._populate_sidebar()
        
        # 2. 右侧内容区 (TabWidget)
        self.tab_widget = QTabWidget()
        self.tab_widget.setTabsClosable(True)
        self.tab_widget.setMovable(True)
        self.tab_widget.tabCloseRequested.connect(self._close_tab)
        self.tab_widget.setObjectName("main_tabs")
        
        # 2.1 添加 "所有工具" (Home) Tab
        # Home Tab is special: not closable (usually) or re-openable.
        self.home_widget = HomeWidget()
        self.home_widget.tool_selected.connect(self._open_module_by_id)
        
        # Add Home Tab
        self.tab_widget.addTab(self.home_widget, "所有工具")
        
        from PySide6.QtWidgets import QTabBar
        # Remove close button for Home Tab (index 0)
        self.tab_widget.tabBar().setTabButton(0, QTabBar.RightSide, None)
        self.tab_widget.tabBar().setTabButton(0, QTabBar.LeftSide, None)
        
        # Update Home Grid with available modules
        self._refresh_home_grid()

        # 布局组合
        main_layout.addWidget(sidebar_container)
        main_layout.addWidget(self.tab_widget)
        
        # 状态栏
        self.status_bar = self.statusBar()
        self.status_bar.showMessage("Ready")
        self._init_status_bar_widgets()

    def _populate_sidebar(self):
        """Populate the sidebar with Categories and Tools"""
        self.sidebar.clear()
        
        # Define Structure
        # Format: (Category Name, Icon, [ (Tool Name, Tool ID, Icon, Module Path) ])
        # Tool ID matches the module key
        self.menu_structure = [
            ("通用", "resources/icons/home.svg", [
                ("所有工具", "home", "resources/icons/home.svg", None)
            ]),
            ("连接 (Connectivity)", "resources/icons/network.svg", [
                ("SSH Terminal", "terminal", "resources/icons/terminal.svg", "modules.terminal.TerminalModule"),
                ("API Client", "api_client", "resources/icons/api.svg", "modules.quantum_link.QuantumLinkModule"),
            ]),
            ("监控 (Monitoring)", "resources/icons/monitor.svg", [
                ("System Monitor", "monitor", "resources/icons/monitor.svg", "modules.monitor.MonitorModule"),
                ("Log Viewer", "logs", "resources/icons/logs.svg", "modules.log_viewer.LogViewerModule"),
            ]),
            ("数据存储 (Data)", "resources/icons/database.svg", [
                ("Database Manager", "database", "resources/icons/database.svg", "modules.database.DatabaseModule"),
                ("Redis Manager", "redis", "resources/icons/redis.svg", "modules.redis_manager.RedisManagerModule"),
                ("Elasticsearch", "es", "resources/icons/es.svg", None), # Placeholder
                ("Kafka", "kafka", "resources/icons/kafka.svg", None), # Placeholder
            ]),
            ("开发工具 (Utilities)", "resources/icons/tools.svg", [
                ("DevToys", "devtoys", "resources/icons/tools.svg", "modules.devtoys.DevToysModule"),
                ("Docker", "docker", "resources/icons/docker.svg", None), # Placeholder
            ])
        ]
        
        for category, cat_icon, items in self.menu_structure:
            if category == "通用":
                # Special case: Top level items without category expansion
                for name, tid, icon, path in items:
                    item = QTreeWidgetItem(self.sidebar)
                    item.setText(0, name)
                    item.setIcon(0, QIcon(icon))
                    item.setData(0, Qt.UserRole, path)
                    item.setData(0, Qt.UserRole + 1, tid)
            else:
                # Category
                cat_item = QTreeWidgetItem(self.sidebar)
                cat_item.setText(0, category)
                cat_item.setExpanded(True)
                # cat_item.setIcon(0, QIcon(cat_icon)) # Optional category icon
                
                for name, tid, icon, path in items:
                    item = QTreeWidgetItem(cat_item)
                    item.setText(0, name)
                    item.setIcon(0, QIcon(icon))
                    item.setData(0, Qt.UserRole, path)
                    item.setData(0, Qt.UserRole + 1, tid)

    def _refresh_home_grid(self):
        """Refresh the cards in HomeWidget based on menu structure"""
        tools_list = []
        for category, _, items in self.menu_structure:
            if category == "通用": continue # Skip "All Tools" link
            
            for name, tid, icon, path in items:
                desc = f"{category} - {name}" # Simple description for now
                tools_list.append({
                    'id': tid,
                    'title': name,
                    'desc': desc,
                    'icon': icon
                })
        self.home_widget.set_tools(tools_list)

    def _filter_sidebar(self, text):
        """Filter sidebar items based on search text"""
        search_text = text.lower()
        
        # Iterate over top-level items (categories)
        for i in range(self.sidebar.topLevelItemCount()):
            category_item = self.sidebar.topLevelItem(i)
            category_match = False
            
            # Check children
            for j in range(category_item.childCount()):
                child_item = category_item.child(j)
                child_text = child_item.text(0).lower()
                
                if search_text in child_text:
                    child_item.setHidden(False)
                    category_match = True
                else:
                    child_item.setHidden(True)
            
            # Special case for "All Tools" (no children, usually)
            if category_item.childCount() == 0:
                if search_text in category_item.text(0).lower():
                     category_item.setHidden(False)
                else:
                     category_item.setHidden(True)
            else:
                # If category has matches, show it and expand it.
                # If category name itself matches? (Optional: show all children?)
                # For now, only show matching children.
                if category_match:
                    category_item.setHidden(False)
                    category_item.setExpanded(True)
                else:
                    category_item.setHidden(True)

    def _on_sidebar_item_clicked(self, item, column):
        """Handle sidebar click"""
        module_path = item.data(0, Qt.UserRole)
        tool_id = item.data(0, Qt.UserRole + 1)
        
        if tool_id == "home":
            self.tab_widget.setCurrentIndex(0)
            return
            
        if module_path:
            self._open_module(item.text(0), module_path)
        elif tool_id:
             self.show_status_message(f"Tool '{item.text(0)}' not implemented yet.")

    def _open_module_by_id(self, tool_id):
        """Open module by ID (called from HomeWidget)"""
        # Find the module info from structure
        for category, _, items in self.menu_structure:
            for name, tid, icon, path in items:
                if tid == tool_id:
                    if path:
                        self._open_module(name, path)
                    else:
                        self.show_status_message(f"Tool '{name}' not implemented yet.")
                    return

    def _open_module(self, name, module_path):
        """Open or focus a module tab"""
        # Check if exists
        for i in range(self.tab_widget.count()):
            if self.tab_widget.tabText(i) == name:
                self.tab_widget.setCurrentIndex(i)
                return

        # Load new
        self._load_and_add_module(name, module_path)

    def _load_and_add_module(self, name, module_path):
        """动态加载模块并添加到 Tab"""
        try:
            # 动态导入
            import importlib
            # module_path format: "package.module.Class"
            pkg_path, class_name = module_path.rsplit('.', 1)
            module = importlib.import_module(pkg_path)
            module_class = getattr(module, class_name)
            
            # 实例化
            instance = module_class()
            
            # 获取 Widget
            if hasattr(instance, 'init_ui'):
                widget = instance.init_ui()
            elif isinstance(instance, QWidget):
                widget = instance
            else:
                widget = QLabel(f"Failed to load UI for {name}")
            
            # 添加到 Tab
            index = self.tab_widget.addTab(widget, name)
            self.tab_widget.setCurrentIndex(index)
            
        except ImportError as e:
            self.show_status_message(f"Error importing {name}: {e}")
        except AttributeError as e:
            self.show_status_message(f"Error loading {name}: {e}")
        except Exception as e:
            self.show_status_message(f"Unknown error loading {name}: {e}")

    def _close_tab(self, index):
        if index == 0: return # Protect Home Tab
        widget = self.tab_widget.widget(index)
        self.tab_widget.removeTab(index)
        # Optional: Clean up widget resources if needed
        # widget.deleteLater()

    def show_status_message(self, message):
        self.status_bar.showMessage(message, 5000)

    # 保留旧接口以防兼容性问题，但标记为废弃或重定向
    def _on_sidebar_changed(self, index):
        pass

    def closeEvent(self, event):
        """窗口关闭事件：保存配置"""
        config_manager.set("window_size", [self.width(), self.height()])
        super().closeEvent(event)

    def _init_status_bar_widgets(self):
        """初始化状态栏右侧的常驻组件"""
        # 1. Connection Status
        self.lbl_conn = QLabel("🔌 Disconnected")
        self.lbl_conn.setStyleSheet("padding: 0 10px; color: #666666;")
        self.status_bar.addPermanentWidget(self.lbl_conn)
        
        # 2. CPU (Placeholder)
        self.lbl_cpu = QLabel("📈 CPU: 0%")
        self.lbl_cpu.setStyleSheet("padding: 0 10px; color: #333333;")
        self.status_bar.addPermanentWidget(self.lbl_cpu)
        
        # 3. Memory (Placeholder)
        self.lbl_mem = QLabel("💾 MEM: 0%")
        self.lbl_mem.setStyleSheet("padding: 0 10px; color: #333333;")
        self.status_bar.addPermanentWidget(self.lbl_mem)
        
        # 4. Clock
        self.lbl_time = QLabel()
        self.lbl_time.setStyleSheet("padding: 0 10px; font-family: 'Consolas'; font-weight: bold; color: #333333;")
        self.status_bar.addPermanentWidget(self.lbl_time)
        
        # Timer for clock
        from PySide6.QtCore import QTimer, QDateTime
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_time)
        self.timer.start(1000)
        self._update_time()

    def _update_time(self):
        from PySide6.QtCore import QDateTime
        now = QDateTime.currentDateTime()
        self.lbl_time.setText(f"🕒 {now.toString('yyyy-MM-dd HH:mm:ss')}")

    def _add_sidebar_item(self, icon_path, tooltip, module_path):
        # Legacy method support, reroute to new system or ignore
        pass
