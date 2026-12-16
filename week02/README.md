# 第 2 周 · Python 基础

## 要交什么

一个 Python 脚本：读一个 JSON 通讯录文件，按部门统计人数后打印出来。
- 脚本和你用来测试的 JSON 文件都放在这里
- 在下面贴一次运行的输出

## 我的说明

### 1. 我做了什么
先在 Windows PyCharm 中完成调试验证，再迁移至 WSL2 环境运行。脚本 `count_dept.py` 使用 Python 标准库实现，涵盖了以下核心语法与机制：
- **文件读写与 JSON 序列化/反序列化**：使用 `with open(..., encoding="utf-8")` 搭配 `json.load()` 读取并解析通讯录；当默认文件 `contacts.json` 不存在时，自动调用 `json.dump()` 初始化生成包含 7 条记录的测试文件；统计完成后使用 `json.dumps(..., ensure_ascii=False, indent=2)` 将汇总结果序列化为格式化 JSON 输出。
- **异常处理与分支循环**：通过 `try ... except` 捕获 `FileNotFoundError`、`json.JSONDecodeError` 和 `ValueError`；使用 `if / elif / else` 校验 JSON 顶层结构（同时兼容列表 `[...]` 与 `{"contacts": [...]}` 对象格式）并对空部门记录兜底归入 `未分配部门`。
- **基础数据结构与函数封装**：拆分为 `load_contacts`、`save_contacts`、`add_contact`、`get_department`、`count_by_department`、`print_report` 6 个函数；使用**元组** `DEPT_KEYS` 定义不可变的候选部门字段名，**集合** `seen_phones` 过滤重复手机号记录，**字典** `dept_counts` 累加各部门人数，**列表** `sorted_items` 按人数降序排列输出。

### 2. 怎么运行
在仓库根目录（`trainee-homework`）下执行以下命令（未传参时默认读取并自动初始化同目录下的 `contacts.json`，也可在命令后传入其他 JSON 文件路径）：

```bash
python3 week02/count_dept.py
```

### 3. 运行输出
在包含 7 条测试数据（含 1 条重复手机号与 1 条空部门记录）的 `contacts.json` 上运行，终端输出如下：

```text
======================================
通讯录文件：contacts.json
======================================
  研发部：3 人
  产品部：1 人
  运维部：1 人
  未分配部门：1 人
--------------------------------------
部门总数：4 个 | 有效人数：6 人 | 过滤重复：1 条
======================================
JSON 序列化输出结果：
{
  "total_departments": 4,
  "total_people": 6,
  "skipped_duplicates": 1,
  "departments": {
    "研发部": 3,
    "产品部": 1,
    "运维部": 1,
    "未分配部门": 1
  }
}
```

![脚本运行结果](./result.png)

### 4. 遇到的问题与解决
- **初始化空文件导致 JSON 解析报错**：最初捕获 `FileNotFoundError` 时仅用 `"w"` 模式创建空文件而未写入合法 JSON，导致后续 `json.load()` 抛出 `JSONDecodeError`；改为捕获异常后直接调用 `save_contacts([])` 写入合法空列表并填充测试数据。
- **跨平台路径与换行符兼容**：使用 `os.path.dirname(os.path.abspath(__file__))` 定位脚本所在目录，确保在仓库根目录或 `week02/` 子目录下运行都能准确找到 `contacts.json`；从 Windows PyCharm 复制脚本到 WSL 后使用 `sed -i 's/\r$//'` 转换 `CRLF` 换行符，避免直接执行时 shebang 报错。
