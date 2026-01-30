```markdown
# Postman 功能需求规格书（供 AI 辅助开发使用）  
**目标**：在 OmniDevTool 中实现一个轻量级、内嵌式 API 测试工具模块，功能对标 Postman 核心流程，但专注本地化、SSH 环境集成与 Java 开发者体验  

---

## 🧩 模块名称  
`modules/api_client/`  

> **定位**：不是完整的 Postman 替代品，而是一个“轻量级 API 调试终端”，专为**Java 微服务开发者**设计 —— 快速测试本地或远程部署的 `/api/v1/users`、`/actuator/health`、`/oauth2/token` 等端点，无需切换浏览器或独立工具。

---

## ✅ 核心功能需求（按优先级排序）

### 1. 请求构建器（Request Builder）  
**目标**：以图形化方式构建 HTTP 请求，支持常见方法和头部。

| 字段 | 要求 | 实现细节 |
|------|------|----------|
| **HTTP Method** | 下拉选择 | `GET`, `POST`, `PUT`, `DELETE`, `PATCH`, `HEAD`, `OPTIONS` |
| **URL** | 输入框 + 自动补全 | 支持变量 `${HOST}`、`${PORT}`，从 `config.py` 加载默认值（如：`http://${host}:${port}/api`） |
| **Headers** | Key-Value 表格 | 支持动态编辑，预置常用头：<br>`Content-Type: application/json`<br>`Authorization: Bearer <token>`<br>`User-Agent: OmniDevTool/1.0` |
| **Body** | 多模式切换 | - `none`<br>- `raw` → 可选格式：`JSON`（默认）、`XML`、`Text`<br>- `form-data` → 支持文件上传（`file://` 本地路径）<br>- `x-www-form-urlencoded` |
| **Params (Query)** | Key-Value 表格 | 自动拼接至 URL 末尾，支持同名 Key（数组） |

> 🛠️ **UI 实现**：使用 `QTableWidget` 或 `QListWidget` 组合，支持增删行、拖拽排序。

---

### 2. 环境与变量管理（Environments & Variables）  
**目标**：在不同部署环境间快速切换，避免硬编码 URL。

| 功能 | 要求 | 实现细节 |
|------|------|----------|
| **环境列表** | 预置 + 可创建 | `dev`, `staging`, `prod`（默认）<br>支持用户新增（如：`local-docker`） |
| **变量作用域** | 环境变量 > 全局变量 | 在请求中使用 `{{host}}`、`{{token}}` 替代硬编码<br>当切换环境时，自动替换所有请求中的变量 |
| **变量编辑器** | 弹窗编辑器 | 点击右上角图标 → 弹出 `QDialog`，列出当前环境所有变量（Key / Value / Description） |
| **变量来源** | 支持导入 | 支持从 `.json` 文件（Postman 环境格式）导入变量 |

> ✅ **示例**：  
> 环境 `dev`：`{ "host": "localhost:8080", "token": "abc123" }`  
> 请求 URL：`https://{{host}}/api/users` → 自动解析为 `https://localhost:8080/api/users`

---

### 3. 请求执行与响应展示（Request Execution & Response View）  
**目标**：发送请求并清晰展示响应，支持多格式渲染。

| 功能 | 要求 | 实现细节 |
|------|------|----------|
| **发送按钮** | 单按钮触发 | 标签为 “Send” + 进度指示器（加载中 → ✅ / ❌） |
| **响应状态码** | 高亮显示 | `2xx` → 绿色，`4xx` → 橙色，`5xx` → 红色 |
| **响应头** | Key-Value 表格 | 显示所有 HTTP Header，支持复制完整响应头 |
| **响应体** | 智能渲染 | 自动检测格式：<br>- `application/json` → 格式化 + 折叠/展开<br>- `application/xml` → 高亮语法<br>- `text/html` → 显示为网页预览（QTextBrowser）<br>- `image/*` → 显示缩略图（使用 QPixmap）<br>- `text/plain` → 固定宽度字体显示 |
| **响应时间** | 显示延迟 | 精确到毫秒（`time.perf_counter()` 计算） |
| **下载响应** | 支持保存 | “Save Response” 按钮 → 保存为 `.json`, `.txt`, `.xml`，文件名自动包含时间戳 |

> 🛠️ **UI 实现**：使用 `QTabWidget` 分页显示：Header / Body / Cookies / Timeline

---

### 4. 历史请求记录（History）  
**目标**：保留最近 100 条请求，支持快速复用。

| 功能 | 要求 | 实现细节 |
|------|------|----------|
| **自动记录** | 每次成功请求存入 | 存储：Method、URL、Headers、Body、Response Size、Time |
| **历史面板** | 左侧树状列表 | 按 “最近使用” 排序，支持按 URL 关键词搜索（`/api/user`） |
| **重发请求** | 双击/右键 → “Re-Send” | 恢复请求内容（含变量）至请求构建器，无需手动重建 |
| **清除历史** | 清空按钮 | 清除本地历史（不影响配置文件） |

> 💡 建议：历史数据存储为 `~/.omnidevtool/api_history.json`

---

### 5. 脚本与自动化（Pre-request / Tests Scripts）  
**目标**：支持轻量级 JS 脚本，用于请求前设置和结果断言（简化版 Postman Script）。

| 功能 | 要求 | 实现细节 |
|------|------|----------|
| **Pre-request Script** | 可选 | 允许用户编写 Python 代码片段（非 JS），在请求前执行：<br>```python<br>import uuid<br>env['request_id'] = str(uuid.uuid4())<br>req.headers['X-Request-ID'] = env['request_id']<br>``` |
| **Tests Script** | 可选 | 请求后执行断言逻辑（必须是 Python）：<br>```python<br>assert res.status_code == 200, "Expected 200"<br>assert "userId" in res.json(), "Response missing userId"<br>env['last_user_id'] = res.json()['userId']<br>```<br>支持 `console.log()` 输出到下方控制台 |
| **执行上下文** | 可访问对象 | - `req`: 请求对象（Method, URL, Headers, Body）<br>- `res`: 响应对象（Status, Headers, Body as dict）<br>- `env`: 当前环境变量字典<br>- `console`: print() 映射至 UI 控制台 |
| **脚本编辑器** | 多行文本框 | 支持语法高亮（Python）、缩进自动补全 |

> 🚫 **不支持**：异步请求、HTTP 链式调用、复杂循环。（保持简单，避免过度复杂）

---

### 6. 集成与交互（Integration with Other Modules）  
**目标**：打破模块边界，实现“一键跳转”。

| 功能 | 要求 | 实现细节 |
|------|------|----------|
| **→ Log Viewer** | 自动导入响应 | 若响应为 JSON 且包含 `message` 或 `stackTrace` 字段，自动触发 `event_bus.log_line_received.emit("API Response", json_str)`，在日志模块中高亮显示 |
| **→ DevToys** | 响应体一键处理 | 在响应体上右键 → “Copy to Base64 Tool” / “Format as JSON” / “Hash as MD5” |
| **→ SSH Terminal** | 执行 curl 命令 | 在请求构建器中点击 “Copy as cURL” → 复制生成命令：<br>`curl -X GET "http://localhost:8080/api/users" -H "Authorization: Bearer abc"`<br>支持“在 SSH 终端执行”按钮 → 自动切换到 SSH 模块并粘贴执行 |
| **→ Database** | 保存响应结果 | 支持按钮 “Save Response → DB” → 将 JSON 结构插入数据库（要求表结构匹配） |

---

## ⚙️ 数据存储结构（本地持久化）

所有配置与历史数据保存在本地，**不依赖远程服务器**。

| 文件路径 | 格式 | 内容 |
|----------|------|------|
| `~/.omnidevtool/api/environments.json` | JSON | ```json<br>{<br>  "dev": { "host": "localhost:8080", "token": "abc" },<br>  "prod": { "host": "api.prod.com", "token": "xyz" }<br>}<br>``` |
| `~/.omnidevtool/api/collections.json` | JSON | 保存用户创建的请求集合（支持分目录） |
| `~/.omnidevtool/api/history.json` | JSON | ```json<br>[<br>  {<br>    "id": "uuid",<br>    "method": "GET",<br>    "url": "http://localhost:8080/api/users",<br>    "headers": {},<br>    "body": "",<br>    "response": { "status": 200, "body": "...", "time_ms": 42 },<br>    "timestamp": "2026-01-29T10:00:00Z"<br>  }<br>]``` |


---

## 🎯 用户体验约束（Dev-Friendly）

- ✔️ **不依赖浏览器**：完全内嵌，无弹窗或外部进程。
- ✔️ **响应速度优先**：即使 200ms 请求，UI 也要在 50ms 内刷新。
- ✔️ **中文支持**：所有界面、提示、日志支持 UTF-8。
- ✔️ **热键友好**：
  - `Ctrl+R`：重新发送
  - `Ctrl+Shift+D`：复制为 cURL
  - `Ctrl+V`：粘贴 Body
  - `Ctrl+Shift+H`：快速打开历史面板
- ✔️ **Java 开发者专属优化**：
  - 自动识别 Spring Boot 响应（含 `data`, `code`, `msg` 字段）
  - 自动检测 `401` + `WWW-Authenticate` → 提示 “Token 已过期？”
  - 支持 `@Value("${server.port}")` 类型的配置映射

---

## 🚫 不包含的功能（明确排除）

- ✖️ 团队协作（共享集合、评论）
- ✖️ 自动化测试运行器 / CI/CD 集成
- ✖️ Mock Server / 模拟响应
- ✖️ 监控与性能分析（如压力测试）
- ✖️ OAuth2 客户端流自动登录（仅支持手动设置 Token）

---

## ✅ 开发验收标准（Definition of Done）

| 项目 | 达成条件 |
|------|----------|
| **请求构建** | 支持所有 HTTP 方法、Header、Body（JSON/FormData）并正确发送 |
| **变量替换** | `{{host}}` 在请求中能被环境变量正确替换 |
| **响应渲染** | JSON/XML/HTML/图片能正确识别并展示，响应头可复制 |
| **历史记录** | 列表可滚动、可搜索、可重发，重启后不丢失 |
| **脚本执行** | Pre-request 与 Tests 脚本能修改请求或断言，控制台输出正常 |
| **集成能力** | 可“一键发送到终端”、“保存到日志”、“转到 DevToys” |
| **稳定性** | 无内存泄漏，发送 100 次请求后无 UI 卡顿 |
| **UI 一致性** | 风格与 OmniDevTool 全局暗色主题匹配，字体使用 Consolas/Cascadia Mono |

---

> 📌 **最终目标**  
> 你不是在开发一个 Postman，  
> 而是在为 Java 开发者打造一个 **「轻量、本地、无缝衔接」的 API 调试终端**。  
> 它不需要 90% 的功能，  
> 只需要 5% 的功能，  
> 但那 5%，必须在你**用 SSH 登录服务器后，10秒内**完成对 `/health` 的一次请求、查看并复制——  
> **这，就是胜利。**
```