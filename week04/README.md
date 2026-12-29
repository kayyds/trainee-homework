# 第 4 周 · 阶段一结业项目

截止：2026-12-29 23:59（北京时间）

## 要交什么

待办清单服务，要求见[课程页](https://minrit.github.io/trainee-2027/)「阶段一验收」：

- 用 Python 写，数据存 SQLite
- `GET /todos`、`POST /todos`、`GET /todos?q=关键词`
- 这个文件夹里的 README 要写清楚从零开始怎么跑起来，并附 curl 调用示例
- 至少 5 次能看懂在改什么的提交

## 我的说明

### 我做了什么
使用 Python 标准库（`http.server`、`sqlite3`、`json`、`urllib.parse`）实现了零第三方依赖的待办清单 HTTP 服务，数据持久化存储在本地 SQLite 数据库（`week04/todos.db`）中，并配置了 `.gitignore` 防止数据库文件和缓存文件入库。

### 文件说明

```text
week04/
├── .gitignore   # 忽略 todos.db、__pycache__/、编辑器配置等无关文件
├── app.py       # HTTP 服务入口、路由分发、参数校验与 JSON 响应
├── db.py        # SQLite 连接管理、建表初始化与参数化查询
└── README.md    # 启动步骤、接口说明与 curl 调用示例
```

> 首次启动后会在 `week04/` 下自动生成 `todos.db`，该文件已被 `.gitignore` 忽略，不会提交到仓库。

### 从零开始运行

环境要求：Python 3.8+（仅使用标准库，无需执行 `pip install`）和 `curl`。

1. 克隆并进入仓库根目录（若已克隆请跳过）：

```bash
git clone https://github.com/kayyds/trainee-homework.git
```

```bash
cd trainee-homework
```

2. 启动待办清单服务（监听 `[http://127.0.0.1:8000](http://127.0.0.1:8000)`）：

```bash
python3 week04/app.py
```

终端打印以下提示即表示启动成功（**保持该终端运行，另开一个新的 WSL 终端执行下面的 `curl` 命令**）：

```text
待办清单服务已启动：http://127.0.0.1:8000/todos （按 Ctrl+C 或点停止按钮退出）
```

> 若在 `week04/` 目录下直接运行 `python3 app.py` 同样可行，数据库文件固定读写 `week04/todos.db`。

### 数据库表结构

`todos` 表（启动时由 `db.py` 的 `init_db()` 通过 `CREATE TABLE IF NOT EXISTS` 自动创建）：

| 字段 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | 自增主键 |
| `title` | `TEXT` | `NOT NULL` | 待办内容 |
| `done` | `INTEGER` | `NOT NULL DEFAULT 0` | 是否完成（SQLite 存 `0`/`1`，JSON 返回 `false`/`true`） |
| `created_at` | `TEXT` | `NOT NULL` | 创建时间（`YYYY-MM-DD HH:MM:SS`） |

### 接口一览

| 方法与路径 | 说明 | 成功状态码 | 异常状态码 |
| :--- | :--- | :--- | :--- |
| `GET /todos` | 返回全部待办（JSON 数组） | `200 OK` | - |
| `POST /todos` | 新增一条待办（`title` 必填非空字符串，`done` 可选布尔值） | `201 Created` | `400 Bad Request` |
| `GET /todos?q=关键词` | 按标题模糊过滤（参数化 `LIKE` 查询） | `200 OK` | `400`（空 `q`）/ `404`（查无结果） |
| 其他路径 | 未知接口兜底 | - | `404 Not Found` |

### `curl` 调用示例（点击代码块右上角复制按钮即可直接运行）

> 所有示例均为 WSL / Bash 单行命令；若终端配置了全局代理且请求 `127.0.0.1` 失败，请在 `curl` 后加上 `--noproxy '*'`。

1. 新增中文待办（预期 `201 Created`）：

```bash
curl -i -X POST http://127.0.0.1:8000/todos -H "Content-Type: application/json" -d '{"title": "复习 SQL 关联查询"}'
```

2. 新增英文且已完成的待办（预期 `201 Created`）：

```bash
curl -i -X POST http://127.0.0.1:8000/todos -H "Content-Type: application/json" -d '{"title": "learn HTTP", "done": true}'
```

3. 查询全部待办（预期 `200 OK`）：

```bash
curl -i http://127.0.0.1:8000/todos
```

4. 按英文关键词过滤（预期 `200 OK`）：

```bash
curl -i "http://127.0.0.1:8000/todos?q=HTTP"
```

5. 按中文关键词过滤（预期 `200 OK`）：

```bash
curl -i -G --data-urlencode "q=复习" http://127.0.0.1:8000/todos
```

6. 查无匹配记录（预期 `404 Not Found`）：

```bash
curl -i -G --data-urlencode "q=不存在的待办" http://127.0.0.1:8000/todos
```

7. 空关键词参数（预期 `400 Bad Request`）：

```bash
curl -i "http://127.0.0.1:8000/todos?q="
```

8. 非法 JSON 请求体（预期 `400 Bad Request`）：

```bash
curl -i -X POST http://127.0.0.1:8000/todos -H "Content-Type: application/json" -d 'not-json'
```

9. 缺少 `title` 字段（预期 `400 Bad Request`）：

```bash
curl -i -X POST http://127.0.0.1:8000/todos -H "Content-Type: application/json" -d '{}'
```

10. 访问不存在的路径（预期 `404 Not Found`）：

```bash
curl -i http://127.0.0.1:8000/unknown
```

### 验证重启后数据持久化

1. 在运行服务的终端按 `Ctrl + C` 停止服务。
2. 再次执行 `python3 week04/app.py` 重启服务。
3. 在另一个终端执行 `curl -i [http://127.0.0.1:8000/todos](http://127.0.0.1:8000/todos)`，此前写入的待办记录和 `id` 依然完整保留。

### 遇到的问题与解决

- **`Content-Length` 与中文长度**：HTTP 按字节数计算响应长度，一个中文在 UTF-8 中通常占 3 字节。`send_json()` 先执行 `.encode("utf-8")` 再取 `len(body)`，避免中文 JSON 被截断。
- **空查询参数 `?q=` 被忽略**：默认情况下 `parse_qs()` 会丢弃空值参数，导致 `?q=` 误返回全量列表。改为 `parse_qs(parsed.query, keep_blank_values=True)` 后可正确拦截并返回 `400`。
- **SQLite 布尔值与 SQL 注入**：SQLite 无独立布尔列类型，用 `INTEGER`（`0`/`1`）存储并在返回前转为 Python 布尔值；所有查询均使用 `?` 参数化占位符防止 SQL 注入。
- **Windows 与 WSL 换行符 / 权限差异**：从 Windows 挂载盘迁入代码时通过 `sed -i 's/\r$//'` 和 `chmod 644` 统一为 `LF` 换行与普通文件权限。
- **命令复制踩坑**：多行 `curl` 从富文本处复制时容易出现 `\\` 转义和 Markdown 链接括号报错，现已改为单行独立代码块，支持一键复制运行；Windows PowerShell 5.1 下调用时需改用 `curl.exe` 并转义双引号。
