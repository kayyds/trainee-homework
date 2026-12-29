from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from urllib.parse import urlparse

from db import create_todo, init_db, list_todos

HOST = "127.0.0.1"
PORT = 8000


class TodoHandler(BaseHTTPRequestHandler):
    """处理待办清单 HTTP 请求。"""

    def send_json(self, status_code, payload):
        """把 Python 列表或字典序列化为 UTF-8 JSON 并写回 HTTP 响应。"""
        body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read_json_body(self):
        """读取并解析请求体中的 JSON；格式不合法时抛出 ValueError。"""
        raw_length = self.headers.get("Content-Length")
        if raw_length is None:
            raise ValueError("缺少 Content-Length 请求头")

        try:
            content_length = int(raw_length)
        except ValueError:
            raise ValueError("Content-Length 必须是整数")

        if content_length <= 0:
            raise ValueError("请求体不能为空")

        raw_body = self.rfile.read(content_length)
        try:
            return json.loads(raw_body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise ValueError("请求体不是合法的 UTF-8 JSON")

    def do_GET(self):
        """处理 GET 请求（当前阶段实现 GET /todos 返回全部待办）。"""
        parsed = urlparse(self.path)

        if parsed.path == "/todos":
            todos = list_todos()
            self.send_json(200, todos)
        else:
            self.send_json(404, {"error": "接口不存在"})

    def do_POST(self):
        """处理 POST /todos 新增一条待办，格式错误时返回 400。"""
        parsed = urlparse(self.path)

        if parsed.path != "/todos":
            self.send_json(404, {"error": "接口不存在"})
            return

        try:
            data = self.read_json_body()
        except ValueError as err:
            self.send_json(400, {"error": str(err)})
            return

        if not isinstance(data, dict):
            self.send_json(400, {"error": "JSON 顶层必须是对象，例如 {\"title\": \"买牛奶\"}"})
            return

        title = data.get("title")
        if not isinstance(title, str) or not title.strip():
            self.send_json(400, {"error": "title 必须是非空字符串"})
            return

        done = data.get("done", False)
        if not isinstance(done, bool):
            self.send_json(400, {"error": "done 必须是布尔值（true 或 false）"})
            return

        todo = create_todo(title.strip(), done=done)
        self.send_json(201, todo)


def run_server():
    init_db()
    server = ThreadingHTTPServer((HOST, PORT), TodoHandler)
    print(f"待办清单服务已启动：http://{HOST}:{PORT}/todos （按 Ctrl+C 或点停止按钮退出）")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n收到退出信号，服务已停止。")
    finally:
        server.server_close()


if __name__ == "__main__":
    run_server()
