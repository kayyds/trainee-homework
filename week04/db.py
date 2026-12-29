import sqlite3
from datetime import datetime
from pathlib import Path

# 把数据库文件固定放在 week04 目录下，无论从哪个路径启动服务都读同一个文件
BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DB_PATH = BASE_DIR / "todos.db"


def get_connection(db_path=DEFAULT_DB_PATH):
    """创建 SQLite 连接，并让查询结果可以通过列名取值。"""
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path=DEFAULT_DB_PATH):
    """初始化 todos 表结构（表已存在时不会覆盖原有数据）。"""
    conn = get_connection(db_path)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS todos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                done INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def row_to_dict(row):
    """把 SQLite 的一行记录转成适合 JSON 序列化的字典。"""
    return {
        "id": row["id"],
        "title": row["title"],
        "done": bool(row["done"]),
        "created_at": row["created_at"],
    }


def create_todo(title, done=False, db_path=DEFAULT_DB_PATH):
    """插入一条新待办，并返回包含自增 id 的完整记录字典。"""
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_connection(db_path)
    try:
        cursor = conn.execute(
            "INSERT INTO todos (title, done, created_at) VALUES (?, ?, ?)",
            (title, int(done), created_at),
        )
        conn.commit()
        new_id = cursor.lastrowid
        row = conn.execute(
            "SELECT id, title, done, created_at FROM todos WHERE id = ?",
            (new_id,),
        ).fetchone()
        return row_to_dict(row)
    finally:
        conn.close()


def list_todos(keyword=None, db_path=DEFAULT_DB_PATH):
    """查询全部待办；传入 keyword 时按标题模糊过滤。"""
    conn = get_connection(db_path)
    try:
        if keyword is None:
            rows = conn.execute(
                "SELECT id, title, done, created_at FROM todos ORDER BY id ASC"
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT id, title, done, created_at FROM todos WHERE title LIKE ? ORDER BY id ASC",
                (f"%{keyword}%",),
            ).fetchall()
        return [row_to_dict(row) for row in rows]
    finally:
        conn.close()


if __name__ == "__main__":
    # 单独运行 db.py 时做一次最小自测（建表、写入、全查、关键词过滤）
    init_db()
    item = create_todo("完成第 4 周结业项目")
    print("新增记录：", item)
    print("全部待办：", list_todos())
    print("搜索 '结业'：", list_todos("结业"))
    print("搜索 '不存在'：", list_todos("不存在"))