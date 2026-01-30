<think>**Understanding the User's Goal**

The user wants a comprehensive development blueprint for their "OmniDevTool" (WindTerm-like Python application).
They need this in a specific format: a Markdown (`.md`) file suitable for reading directly in an IDE.
The content must be structured by functional modules, detailing the development outline, detailed roadmap, and specific functional details for each part (SSH, Monitor, Logs, DB, Redis, Docker, etc.).

**Analyzing the Requirements**

1.  **Format:** Markdown (`.md`).
2.  **Audience:** Java developer building a Python tool. Needs clarity, structure, and technical depth.
3.  **Scope:**
    *   **Core:** Main UI, Config, Plugin System.
    *   **Modules:**
        *   Terminal (SSH).
        *   Server Monitor (The "Perfected" feature).
        *   Smart Logs (Log viewing).
        *   Database (SQL).
        *   NoSQL (Redis).
        *   Docker (Local/Remote).
        *   Middleware (Kafka/ES).
        *   DevToys (Utilities).
4.  **Detail Level:** High. "Development outline," "detailed context," "module function details."

**Structuring the Markdown Document**

I will organize the document logically:
*   **Project Overview:** Tech stack, Architecture.
*   **Phase 1: Foundation (The Skeleton):** Main window, Async, Config.
*   **Phase 2: Core Ops (The Meat):** SSH, Monitor, Logs.
*   **Phase 3: Data & Dev (The Expansion):** DB, Redis, Docker.
*   **Phase 4: Middleware & Tools (The Polish):** Kafka, DevToys.
*   **Technical Standards:** Code style, git flow, etc.

**Drafting Content - Module by Module**

*   **SSH Terminal:** Needs `paramiko` + `pyte`. Key features: resizing, copy-paste, zmodem (maybe too advanced for v1, stick to SFTP), color schemes.
*   **Server Monitor:** This is the differentiator. Dashboard design. `top`/`free`/`iostat` parsing via SSH. JMX/Spring Boot support (since user is Java dev).
*   **Log Viewer:** Large file handling (`mmap`). Regex highlighting. Filtering.
*   **DB/Redis:** Lazy loading for tables. Connection pooling.
*   **Docker:** Python SDK. SSH tunneling.

**Refining the Output**

I will use standard Markdown formatting (headers, lists, code blocks, checkboxes) to make it highly readable in VS Code or IntelliJ. I will ensure the tone is professional and directive ("Implement X," "Ensure Y").

**Self-Correction/Improvement during drafting:**
*   *Initial thought:* detailed code for every function.
*   *Correction:* Too long. The user asked for an "outline and details of functionality," not full implementation code for everything. I should focus on *what* to build and *how* (architecturally), not just pasting code.
*   *Integration:* I must mention how modules talk to each other (e.g., Docker module reusing SSH connections).

**Final Polish of the Markdown Structure:**
1.  **Project Manifest**: Tech stack & Directory structure.
2.  **Dev Phase 1: Core Framework**: UI shell, Plugin loader.
3.  **Dev Phase 2: System & Ops (High Priority)**: Terminal, Monitor, Logs.
4.  **Dev Phase 3: Data Services**: DB, Redis.
5.  **Dev Phase 4: Container & Middleware**: Docker, Kafka/ES.
6.  **Dev Phase 5: Utilities**: DevToys.

Let's generate the response.

</think>这是一个为你量身定制的项目开发大纲文档。你可以直接将以下内容保存为 `PROJECT_ROADMAP.md` 或 `README.md`，放入你的项目根目录，在 PyCharm 或 VSCode 的 Markdown 预览模式下阅读，作为一个长期的开发指南。

***

# OmniDevTool - 全能开发者终端平台  
**项目版本**: 1.0 (MVP 阶段)  
**目标用户**: Java / DevOps 开发者  
**主框架**: Python 3.10+ / PySide6 (Qt 6.7) / asyncio  
**目标**: 集成 SSH、监控、日志、DB、Redis、Docker、DevToys 于一体，超越 WindTerm  

---

## 🧱 项目架构总览

```
OmniDevTool/
├── main.py                     # 启动入口、应用初始化
├── core/
│   ├── __init__.py
│   ├── plugin_base.py          # 插件接口基类 (核心抽象)
│   ├── config.py               # 全局配置 (SSH 仓库、日志路径等)
│   ├── event_bus.py            # 模块间事件总线 (如: "log_line_received")
│   └── thread_pool.py          # 全局异步线程池 (QThreadPool 管理)
├── ui/
│   ├── main_window.py          # 主窗口 (QMainWindow)，含侧边栏、TabWidget
│   ├── components/
│   │   ├── terminal_widget.py  # 自定义终端渲染组件（基于 QGraphicsView）
│   │   ├── smart_table.py      # 支持虚拟滚动的 QTableView 封装
│   │   └── live_plot.py        # PyQtGraph 封装的实时图表控件
│   └── stylesheet.qss          # 全局暗色主题样式表
├── modules/
│   ├── terminal/               # SSH 终端模块
│   │   ├── __init__.py
│   │   ├── controller.py       # 连接管理、命令发送
│   │   ├── emulator.py         # pyte 终端状态机
│   │   └── widget.py           # UI 与事件绑定
│   ├── monitor/
│   │   ├── __init__.py
│   │   ├── collector.py        # 远程系统数据采集（SSH + 解析）
│   │   └── widget.py           # 实时图表 UI
│   ├── log_viewer/
│   │   ├── __init__.py
│   │   ├── parser.py           # Java日志结构化解析 + 堆栈折叠
│   │   ├── loader.py           # mmap大文件流式加载
│   │   └── widget.py           # 支持搜索/过滤的虚拟列表
│   ├── database/
│   │   ├── __init__.py
│   │   ├── connection.py       # SQLAlchemy 连接池
│   │   └── widget.py           # SQL 编辑器 + 结果集（只读版）
│   ├── nosql_redis/
│   │   ├── __init__.py
│   │   ├── client.py           # redis-py 封装（支持 SSH 隧道）
│   │   └── widget.py           # Redis 键树 + 数据编辑器
│   ├── docker_mgr/
│   │   ├── __init__.py
│   │   ├── client.py           # docker SDK（支持 ssh:// 协议）
│   │   └── widget.py           # 容器列表、日志、启动/停止
│   ├── middleware/
│   │   ├── __init__.py
│   │   ├── kafka_client.py     # confluent-kafka 消费者守护
│   │   ├── es_client.py        # elasticsearch-py 查询封装
│   │   └── widget.py           # Kafka/TOPIC 列表 + ES 查询面板
│   └── devtoys/
│       ├── __init__.py
│       ├── json_tool.py        # JSON 格式化/校验/路径提取
│       ├── base64_tool.py
│       ├── jwt_tool.py
│       └── widget.py           # 工具切换面板 + 输入输出区
├── resources/
│   ├── icons/                  # SVG 图标
│   └── samples/                # 示例日志文件
└── requirements.txt
```

---

## 📂 模块开发明细（按优先级排序）

### 1. 核心框架 (Core) —— 开发优先级：⭐⭐⭐⭐⭐

| 文件 | 功能 | 细节 |
|------|------|------|
| `core/plugin_base.py` | 插件生命周期接口 | 定义所有模块必须实现的抽象类：<br>`class BaseModule:`<br>`def init_ui(self) -> QWidget:`<br>`def get_config() -> dict:`<br>`def load_config(config: dict):`<br>`def close():` |
| `core/config.py` | 配置系统 | 使用 `toml` 或 `json` 存储连接信息：<br>```toml<br>[ssh_connections]<br>"prod-server" = {host="192.168.1.10", port=22, user="appuser", key_path="/home/xxx/.ssh/id_rsa"}<br>``` |
| `core/event_bus.py` | 模块通信 | 使用 PyQt `Signal` + `Slot` 实现跨模块事件：<br>`log_line_received = Signal(str, str)`（模块名，日志行）<br>`server_status_changed = Signal(str, float, float)` |
| `core/thread_pool.py` | 异步调度 | 封装 `QThreadPool`，提供统一的 `run_async(fn, callback)` 服务，避免手动管理 `QThread`。所有网络/IO操作必须走此通道。 |

> ✅ 开发完此层，即可启动主窗口，动态加载模块并绑定事件。

---

### 2. SSH 终端模块 (Terminal) —— 优先级：⭐⭐⭐⭐⭐

**核心目标**：实现可用的、可交互的终端，支持 Ctrl+C、Copy/Paste、窗口缩放。

| 文件 | 功能 | 细节 |
|------|------|------|
| `modules/terminal/emulator.py` | Pyte 终端状态机 | - 使用 `pyte.Screen` 和 `pyte.Stream`<br>- 解析 ANSI 转义序列（颜色、光标移动、清屏）<br>- 维护一个 `Screen(row=50, col=120)` 虚拟屏幕，记录每个字符的坐标、颜色 |
| `modules/terminal/controller.py` | SSH 控制器 | - 使用 `asyncssh.connect()` 创建异步 SSH 通道<br>- 发送指令：`await channel.write("ls -la\n")`<br>- 接收输出：通过 `async for data in channel` 推送至 `emulator`<br>- 支持 SSH 密钥、密码认证 |
| `modules/terminal/widget.py` | UI 与交互 | - 基于 `QGraphicsView` + `QGraphicsScene` 自绘终端（**必须**，性能远超 QTextEdit）<br>- 映射 `Screen` 到像素坐标，绘制每个字符（使用 `QPainter.drawText()`）<br>- 实现键盘事件转发：`keyPressEvent` → `channel.write()`<br>- 实现 Copy/Paste：选中文本 → `QApplication.clipboard().setText()` |
| `modules/terminal/__init__.py` | 注册插件 | `class TerminalModule(BaseModule):` 实现 `init_ui()` 返回 widget.py 实例 |

> ⚠️ **高风险点**：中文宽字符对齐、`vim`/`htop` 模式支持。V1.0 实现标准 shell 即可，复杂交互可后续迭代。

---

### 3. 服务器监控 (Monitor) —— 优先级：⭐⭐⭐⭐⭐（你的核心卖点）

**核心目标**：实时可视化 CPU、内存、IO、网络。

| 文件 | 功能 | 细节 |
|------|------|------|
| `modules/monitor/collector.py` | 数据采集 | - 通过 SSH 执行轻量命令：<br>  `cat /proc/loadavg`<br>  `free -b | awk 'NR==2{print $3, $4}'`<br>  `cat /proc/net/dev | grep eth0`<br>- 解析输出并包装为 `{"cpu": 42.5, "mem_used": 8200000000, "net_tx": 250000}`<br>- 以 **1秒** 间隔轮询 |
| `modules/monitor/widget.py` | 图表 UI | - 使用 `live_plot.LivePlot` 控件（基于 `PyQtGraph`）<br>- 创建 3 条曲线：CPU（红色）、Mem（绿色）、Net Tx/Rx（黄色）<br>- 每次收到新数据，调用 `plot_line.addData(x, y)`<br>- 图表自动滚动（仅保留 120 秒数据）<br>- 支持双击重置坐标轴 |
| `core/event_bus.py` | 事件绑定 | `collector.py` 解析后，发布：`server_status_changed.emit("prod-server", cpu, mem)`<br>`widget.py` 订阅该事件，更新图表。 |

> ✅ 优势：**非 top 命令解析**，而是直接读取 `/proc`，准确、高效、跨发行版。

---

### 4. 智能日志查看器 (Log Viewer) —— 优先级：⭐⭐⭐⭐⭐（解决你最大痛点）

**核心目标**：流畅查看 10GB 日志，自动识别 Java 堆栈，支持实时过滤。

| 文件 | 功能 | 细节 |
|------|------|------|
| `modules/log_viewer/loader.py` | 大文件流式加载 | - 使用 `mmap.mmap()` 映射日志文件（无需全量读入内存）<br>- 实现 `get_line(index)` 方法，返回指定行文本<br>- 维护一个日志索引：`{line_num: offset_in_file}`，使用 `seek()` 跳转 |
| `modules/log_viewer/parser.py` | 结构化解析 | - 使用正则匹配 Java 异常：<br>  `r"^\s*at .*?\.java:\d+` → 折叠为可展开块<br>- 识别日志级别：`ERROR|WARN|INFO|DEBUG`<br>- 为每一行生成 `LogEntry` 对象：`{level, content, stack_id, timestamp}` |
| `modules/log_viewer/widget.py` | 智能显示 | - 使用 `smart_table.SmartTable`（继承 QTableView）<br>- 按 `mmap` 索引加载当前屏幕的 200 行（虚拟滚动）<br>- 根据 `LogEntry.level` 设置行背景色：<br>  `ERROR` → #f8d7da，`WARN` → #fff3cd<br>- 支持顶部搜索框：输入 `NullPointerException`，自动高亮并过滤显示行 |
| `core/event_bus.py` | 实时刷新 | - 如果连接的是远程日志（如 `/opt/app/logs/app.log`），`controller.py` 周期性检查文件修改时间<br>- 新增行 → 发送 `log_line_received.emit("app.log", new_line)` → 追加到表格顶部 |

> 🎯 **关键创新**：**虚拟列表 + mmap**，让你能像看 10MB 文件一样流畅看 10GB 日志。

---

### 5. 数据库管理 (Database) —— 优先级：⭐⭐⭐⭐

**核心目标**：简单、稳定、只读查询 + 结果集展示。

| 文件 | 功能 | 细节 |
|------|------|------|
| `modules/database/connection.py` | 连接池 | - 使用 `SQLAlchemy` Core（不使用 ORM）<br>- 支持 `mysql+pymysql`、`postgresql+psycopg2`<br>- 连接配置从 `config.py` 加载 |
| `modules/database/widget.py` | SQL 界面 | - 左侧：连接树（库 → 表）<br>- 中间：SQL 编辑器（`QPlainTextEdit`）<br>- 右侧：`smart_table.SmartTable` 展示结果<br>- 点击“运行” → `connection.execute(sql)` → `fetchall()` → 填充表格<br>- 支持“导出 CSV”按钮 |
| ⚠️ **V1.0 约束** | 不支持： | - 表结构编辑<br>- 数据导入导出<br>- 多结果集 |

> ✅ 建议：仅支持 SELECT 查询，其他操作需用户手动执行 DDL/DML。

---

### 6. Redis 管理 (NoSQL Redis) —— 优先级：⭐⭐⭐

| 文件 | 功能 | 细节 |
|------|------|------|
| `modules/nosql_redis/client.py` | Redis 客户端 | - 使用 `redis.Redis`，连接参数来自配置文件<br>- 支持 SSH 隧道：通过 `paramiko` 建立本地端口转发，连接 `127.0.0.1:6379` |
| `modules/nosql_redis/widget.py` | 键树浏览 | - 使用 `QTreeWidget` 显示键分组（如：`user:1:name` → 3 层树）<br>- 双击键名 → 弹出值查看器（String、Hash、List、ZSet）<br>- 支持“刷新”按钮：`SCAN 0 MATCH * COUNT 100`（避免阻塞） |

---

### 7. Docker 管理 (Docker Manager) —— 优先级：⭐⭐⭐

| 文件 | 功能 | 细节 |
|------|------|------|
| `modules/docker_mgr/client.py` | Docker SDK | - 本地：`docker.from_env()`<br>- 远程：`docker.APIClient(base_url="ssh://user@host")`（SDK 原生支持） |
| `modules/docker_mgr/widget.py` | 容器列表 | - 列表：Container Name, Image, Status, Uptime<br>- 按钮：Start/Stop/Restart/ViewLogs<br>- 点击“ViewLogs” → 调用 `container.logs(stream=True, tail=100)` → 连接到 Log Viewer 模块 |

---

### 8. 中间件 (Kafka/ES) —— 优先级：⭐⭐

| 功能 | 细节 |
|------|------|
| **Kafka** | - 使用 `confluent-kafka-python`<br>- 列出所有 Topic → 点击查看分区/Consumer Group LAG<br>- 保留“Consumer 1”订阅一个 Topic，后台运行，将最新消息发布到 `event_bus.log_line_received`，用于日志展示 |
| **Elasticsearch** | - 查询：`es.search(index="app-logs-*", body={"query": {"match": {"message": "timeout"}}})`<br>- 结果格式化为 JSON 表格展示 |

> ✅ Kafka/ES 支持复用 `Log Viewer` 的显示组件，实现统一日志入口。

---

### 9. DevToys 工具箱 —— 优先级：⭐⭐

| 模块 | 功能 | 实现方式 |
|------|------|----------|
| JSON Tool | 格式化、验证、XPath 查询 | `json.dumps(indent=2)`, `json.loads()`, `jsonpath-ng` |
| Base64 | 编码/解码 | `base64.b64encode()` |
| JWT | 解析、签名验证 | `python-jose` |
| Cron | 表达式解析 | `croniter` |
| UUID | 生成 | `uuid4()` |
| Widget | 左侧选择工具，右侧输入/输出区 | 使用 `QStackedWidget` 切换不同工具面板 |

---

## 🚀 开发路线图（推荐顺序）

| 阶段 | 任务 | 交付物 | 前置条件 |
|------|------|--------|----------|
| **1. 基石** | 实现 `core/` 框架 + 主窗口 + 插件加载 | 可启动的空白框架，能显示 5 个 Tab | 无 |
| **2. 核心** | 实现 `terminal/` 模块 | 可 SSH 登录、输入命令的终端 | 1 |
| **3. 爆点** | 实现 `monitor/` + `log_viewer/` | 实时 CPU 曲线 + 10GB 日志流畅查看 | 2 |
| **4. 增效** | 实现 `database/` + `nosql_redis/` | 可查数据库和 Redis 键值 | 2 |
| **5. 扩展** | 实现 `docker_mgr/` | 查看本地/远程容器 | 1 |
| **6. 环境** | 实现 `middleware/` + `devtoys/` | Kafka 日志集成、工具箱 | 1-5 |

---

## 🛡️ 高级建议（提升健壮性）

1. **异常隔离**：每个模块崩溃不应影响主程序。使用 `try/except` + `QMessageBox` 展示错误。
2. **连接状态指示**：在状态栏显示：`[SSH: Connected] [Redis: Disconnected]`
3. **配置备份**：所有连接配置定期自动备份为 `.bak` 文件。
4. **热更新**：支持在不重启时重新加载配置（通过信号触发）。
5. **日志输出**：程序自己日志记录到 `~/.omnidevtool/debug.log`。

---


```markdown
# OmniDevTool 开发蓝图与架构文档

> **项目目标**: 构建一个基于 Python (PySide6) 的全能型 DevOps 终端。
> **核心理念**: 集成 WindTerm (终端), Navicat (DB), RDM (Redis), DevToys (工具) 于一体。
> **目标用户**: Java 后端开发者 & 运维工程师。

---

## 1. 技术架构与选型 (Tech Stack)

| 层级 | 技术组件 | 说明 |
| :--- | :--- | :--- |
| **GUI 框架** | **PySide6 (Qt 6)** | 支持高性能渲染、QSS 样式、原生窗口管理 |
| **异步内核** | **asyncio + qasync** | 解决 UI 线程与网络 IO (SSH/DB) 的并发冲突 |
| **SSH/终端** | **Paramiko** + **Pyte** | Paramiko 处理协议，Pyte 处理 VT100 字符流解析 |
| **图表渲染** | **PyQtGraph** | 只有它能支撑 60FPS 的实时 CPU/内存波形刷新 |
| **数据库** | **SQLAlchemy** (Core) | 统一处理 MySQL/PostgreSQL/Oracle 连接 |
| **NoSQL** | **redis-py**, **elasticsearch-py** | 官方客户端库 |
| **容器** | **Docker SDK for Python** | 支持 `ssh://` 协议远程管理 |
| **本地存储** | **SQLite** | 存储连接配置、历史记录、Snippet |

---

## 2. 模块化开发大纲 (Development Roadmap)

### 阶段一：地基与框架 (Core Framework)
**目标**: 跑通主窗口，实现侧边栏切换，确立插件化架构。

- [ ] **主窗口 (Main Window)**
    - 布局: 左侧侧边栏 (Sidebar), 右侧多标签页 (TabWidget), 底部状态栏 (StatusBar).
    - 主题: 实现 VSCode 风格的暗黑主题 (`resources/styles/dark.qss`).
- [ ] **配置管理 (Config Manager)**
    - 使用 JSON/SQLite 存储连接信息 (Host, Port, User, Password-Encrypted).
    - 实现全局单例 `ConfigService`.
- [ ] **异步任务池 (Task Runner)**
    - 封装 `QThread` 或 `asyncio` loop，确保网络请求不卡顿 UI.

### 阶段二：运维核心 (System & Ops) - **核心差异化功能**
**目标**: 复刻 WindTerm 体验，并在此基础上增加可视化监控。

#### 2.1 SSH 终端 (Terminal)
- **核心逻辑**:
    - [ ] **连接**: 封装 `Paramiko.SSHClient`.
    - [ ] **仿真**: 对接 `Pyte.Screen` 和 `Pyte.Stream`，将 ANSI 流转换为字符矩阵。
    - [ ] **渲染**: 继承 `QWidget` 自绘终端内容（难点），或使用 `QPlainTextEdit` (简单版).
    - [ ] **交互**: 支持 Resize 事件同步发送至服务器，支持 PTY 伪终端.
    - [ ] **SFTP**: 侧边栏文件树，支持拖拽上传/下载.

#### 2.2 服务器监控 (Server Monitor) - **亮点功能**
> **需求**: 超越 WindTerm，提供 Dashboard 视图。
- **功能细节**:
    - [ ] **数据源**: 建立独立 SSH Channel，每秒执行轻量级脚本 (解析 `/proc/stat`, `/proc/meminfo`).
    - [ ] **UI 展示**:
        - CPU 实时波形 (User/Sys/IOWait).
        - 内存水位图 (Heap/Stack).
        - 网络 IO 吞吐量.
    - [ ] **Java 特供**: 检测到 Java 进程时，自动尝试 `jstat -gc` 获取 JVM 堆内存详情.

#### 2.3 智能日志 (Smart Log Viewer)
> **需求**: 解决 `tail -f` 刷屏快、看不清的问题。
- **功能细节**:
    - [ ] **缓冲池**: 实现 Ring Buffer，内存中只保留最近 1万行。
    - [ ] **高亮引擎**:
        - 自动正则匹配: `ERROR` (红), `WARN` (黄), `INFO` (绿).
        - Java 堆栈折叠: 自动识别 `at com.xxx` 行并折叠，点击展开.
    - [ ] **过滤**: 输入框支持 Regex 实时过滤，不符合的行在渲染层隐藏.
    - [ ] **分片读取**: 针对 GB 级本地日志，使用 `mmap` 实现零拷贝读取.

---

### 阶段三：数据服务 (Data Services)
**目标**: 替代 Navicat 和 RDM.

#### 3.1 关系型数据库 (SQL Manager)
- **功能细节**:
    - [ ] **连接树**: 库 -> 表 -> 视图 -> 存储过程.
    - [ ] **数据网格 (Data Grid)**:
        - 使用 `QTableView` + `QAbstractTableModel`.
        - **核心优化**: 实现 "Lazy Loading" (懒加载)，滚动到底部时自动 Fetch 下 100 行.
    - [ ] **SQL 编辑器**: 支持关键字高亮 (Select, Where, Update).

#### 3.2 Redis 管理 (NoSQL)
- **功能细节**:
    - [ ] **Key 扫描**: 使用 `SCAN` 命令代替 `KEYS *` (防止阻塞生产环境).
    - [ ] **树状视图**: 根据冒号 `:` 自动分层 (`user:profile:1` -> user/profile/1).
    - [ ] **值编辑器**:
        - JSON Value 自动格式化.
        - Hash/Set/ZSet 的表格化编辑.

---

### 阶段四：中间件与容器 (Middleware & Container)

#### 4.1 Docker 管理
- **功能细节**:
    - [ ] **连接**: 支持本地 Sock 和 SSH 远程连接 (`ssh://user@host`).
    - [ ] **容器列表**: 显示 State (Running/Exited), Ports, Image.
    - [ ] **操作**: Start, Stop, Restart, **Exec (进入容器终端)**.
    - [ ] **日志**: 实时 attach 容器 stdout.

#### 4.2 Kafka / Elasticsearch
- **功能细节**:
    - [ ] **Kafka**: 查看 Topic 列表, Consumer Group Lag (积压情况).
    - [ ] **ES**: 索引列表, 基础 JSON DSL 查询.

#### 4.3 DevToys (工具箱)
- **功能细节**:
    - [ ] JSON 格式化/压缩.
    - [ ] Base64/URL 编解码.
    - [ ] JWT Token 解析.
    - [ ] Cron 表达式生成与校验.
    - [ ] UUID 生成器.

---

## 3. 详细开发脉络与步骤 (Step-by-Step Guide)

### 第一步：搭建基础 (Week 1)
1.  创建项目结构：
    ```text
    /core       (配置, SSH基类, 插件接口)
    /ui         (主窗口, 通用组件)
    /modules    (功能实现)
    main.py
    requirements.txt
    ```
2.  实现 `MainWindow`，左侧放置 `QListWidget` 作为导航，右侧放置 `QStackedWidget`。
3.  引入 `qdarkstyle` 或自定义 QSS，确保界面不丑。

### 第二步：攻克 SSH (Week 2-3)
1.  实现 `ConnectionManager`，管理 `paramiko.SSHClient` 实例。
2.  实现简单的 "Command Runner" (输入命令 -> 文本框显示结果)，先别急着做全功能终端。
3.  **迭代**: 引入 `pyte`，尝试在 `QPlainTextEdit` 中正确渲染 `ls -l --color=auto` 的颜色。

### 第三步：实现 Monitor (Week 4)
1.  在 SSH 连接成功后，启动一个后台线程 `MonitorThread`。
2.  线程每秒发送 `cat /proc/stat /proc/meminfo`。
3.  引入 `pyqtgraph`，在 UI 上绘制实时曲线。**这是最能出效果的一步**。

### 第四步：日志与文件 (Week 5)
1.  实现 SFTP 文件树（使用 `paramiko.SFTPClient`）。
2.  实现日志查看器，重点写好正则表达式高亮器 (`QSyntaxHighlighter`).

### 第五步：拓展数据模块 (Week 6+)
1.  先做 Redis（比 SQL 简单）。
2.  再做 Docker（利用现成的 SDK）。
3.  最后攻克 SQL 表格编辑（最复杂）。

---

## 4. 给 Java 开发者的注意事项

1.  **关于并发**: Python 的 `threading` 是假的（有 GIL 锁），计算密集型任务（如大文件解析）会卡死 UI。
    *   *解法*: IO 密集型（SSH/DB）用 `threading` 或 `asyncio` 没问题；计算密集型需小心，尽量分片处理。
2.  **关于内存**: `QTextEdit` 加载 10MB 文本就会卡顿。
    *   *解法*: 必须自行实现“虚拟列表”逻辑，只渲染用户看得到的部分。
3.  **关于代码组织**: 不要像写 Java Bean 一样写 Python 类。多用 `dict`，少用 `DTO`；多用函数组合，少用继承层级。

```