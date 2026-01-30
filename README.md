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