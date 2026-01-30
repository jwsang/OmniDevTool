# OmniDevTool

**全能开发运维终端 / All-in-one DevOps & Development Terminal**

OmniDevTool 是一个旨在超越 WindTerm 和 Navicat 的全能型桌面工具。它集成了运维（SSH、Docker、监控）、后端开发（DB、Redis、Kafka、ES）和开发者工具箱（DevToys），为开发者提供统一、高效的一站式工作台。

基于 Python Ecosystem 构建，采用 PySide6 实现高性能 GUI，专为追求效率的开发者打造。

## ✨ 核心特性 (Features)

### 🚀 已实现 (Current)
*   **模块化插件架构**: 基于 `PluginBase` 的可扩展架构，支持动态加载功能模块。
*   **现代 UI 框架**: 采用 PySide6 构建，支持暗色主题，类似 VSCode 的侧边栏 + 多标签页设计。
*   **监控面板 (Demo)**: 初步集成的服务器监控面板框架。

### 🛠 规划中 (Planned)
*   **终端 (Terminal)**: 高性能 SSH 客户端 (Paramiko + Pyte)，支持 SFTP。
*   **服务器监控 (Monitor)**: 实时可视化服务器指标 (CPU/Mem/Net)，支持告警。
*   **智能日志 (Smart Log)**: 专为 Java/后端开发优化，支持大文件高亮、堆栈折叠、JSON 自动格式化。
*   **数据库管理 (Database)**: 集成 SQL (MySQL/PostgreSQL) 管理功能，替代 Navicat 基础功能。
*   **NoSQL 管理**: 支持 Redis (树状 Key 视图)、Elasticsearch。
*   **Docker 管理**: 本地及远程 Docker 容器管理。
*   **DevToys**: 内置常用开发工具 (JSON 格式化、Base64、JWT 解码等)。

## 🏗 技术栈 (Tech Stack)

*   **GUI**: PySide6 (Qt for Python)
*   **SSH/Terminal**: Paramiko, Pyte
*   **Concurrency**: Asyncio, QAsync
*   **Charts**: PyQtGraph
*   **Data/DB**: SQLAlchemy, Redis-py, Docker SDK

## 📦 安装与运行 (Installation & Usage)

### 前置要求 (Prerequisites)
*   Python 3.10+

### 1. 克隆仓库
```bash
git clone git@github.com:jwsang/OmniDevTool.git
cd OmniDevTool
```

### 2. 安装依赖
建议使用虚拟环境：
```bash
python -m venv venv
# Windows
.\venv\Scripts\activate
# Linux/macOS
source venv/bin/activate

pip install -r requirements.txt
```

### 3. 运行
```bash
python main.py
```

## 📂 项目结构 (Structure)

```text
OmniDevTool/
├── main.py                # 程序入口
├── core/                  # 核心框架 (配置, 插件基类)
├── ui/                    # 通用 UI 组件
├── modules/               # 功能插件目录
│   ├── monitor/           # 监控插件
│   ├── terminal/          # 终端插件 (TODO)
│   ├── log_viewer/        # 日志插件 (TODO)
│   └── ...
└── resources/             # 静态资源
```

## 🤝 贡献 (Contributing)
欢迎提交 Issue 和 Pull Request！

## 📄 许可证 (License)
MIT License
