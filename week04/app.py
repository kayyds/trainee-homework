from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from urllib.parse import urlparse

from db import init_db, list_todos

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

    def do_GET(self):
        """处理 GET 请求（当前阶段实现 GET /todos 返回全部待办）。"""
        parsed = urlparse(self.path)

        if parsed.path == "/todos":
            todos = list_todos()
            self.send_json(200, todos)
        else:
            self.send_json(404, {"error": "接口不存在"})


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
