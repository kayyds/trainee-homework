#这两个是python自带处理http服务的工具,ThreadingHTTPServer接端口 听连接,BaseHTTPRequestHandler处理请求
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
#负责Pyython字典或列表和JSON字符串的相互转换
import json
#urlparse和parse_qs负责拆解url的工具,比如把 /todos?q=HTTP 拆成路径/todos参数q=HTTP
from urllib.parse import parse_qs, urlparse
#把 同目录里的db文件写好的三个函数引进来,这样能确保两个文件管数据库和HTTP连接各司其职
from db import create_todo, init_db, list_todos
#本机的环回地址，只允许本主机进行连接
HOST = "127.0.0.1"
#监听端口号避开了常用端口号
PORT = 8000


class TodoHandler(BaseHTTPRequestHandler):
    """处理待办清单 HTTP 请求。"""
     #把payload(python数据)打包成JSON字节->发状态码->发响应头->结束头->把字节写进响应体
    def send_json(self, status_code, payload):
        """把 Python 列表或字典序列化为 UTF-8 JSON 并写回 HTTP 响应。"""
        #json.dumps()这一步把payload转换成json字符串,.encode("utf-8")把json字符串转换成字节得到body
        body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        #发送状态码
        self.send_response(status_code)
        #告诉客户端发送的是JSON，utf-8编码。客户端根据这个就知道怎么解析响应体了
        self.send_header("Content-Type", "application/json; charset=utf-8")
        #告诉客户端响应体里有多少字节
        self.send_header("Content-Length", str(len(body)))
        """
        http响应的完整结构 状态行+响应头+空行+响应体，end_headers()就是空行,如果没有这个客户端会一直等待头结束卡住
        """
        self.end_headers()
        #写响应体,把body(JSON字节)写进响应体
        self.wfile.write(body)

    #从客户端发来的请求里,读出请求体（JSON字节）,转成python数据返回;格式不对就抛异常
    def read_json_body(self):
        """读取并解析请求体中的 JSON；格式不合法时抛出 ValueError。"""
        #拿到响应头的数据
        raw_length = self.headers.get("Content-Length")
        #判断响应头是否为空,如果为空就抛异常缺少请求头
        if raw_length is None:
            raise ValueError("缺少 Content-Length 请求头")
        #判断请求头是否转换整数成功,如果失败就抛异常content_length必须是整数
        try:
            content_length = int(raw_length)
        except ValueError:
            raise ValueError("Content-Length 必须是整数")

        #长度是0或者是负数说明没有请求体
        if content_length <= 0:
            raise ValueError("请求体不能为空")
        #读请求体,read()只能读整数类型
        raw_body = self.rfile.read(content_length)
        #字节->字符串->python数据,
        try:
            return json.loads(raw_body.decode("utf-8"))
        #如果解码失败或者JSON格式不对,捕获异常,UnicodeDecodeError字节不合法utf-8,json.JSONDecodeError字符串不合法
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise ValueError("请求体不是合法的 UTF-8 JSON")
    """
    处理GET/todos:先判断路径对不对,再判断有没有搜索函数q,然后调list_todos查数据,最后用send_json返回
    """
    def do_GET(self):
        """处理 GET /todos 和 GET /todos?q=关键词。"""
        #拆解路径 "/todos?q=sqlite"   urplarse拆解成两部分:1.parsed.path = "/todos"（纯路径） 2.parsed.query = "q=sqlite"（查询字符串）
        parsed = urlparse(self.path)
        #路由判读 parsed.path不是"/todos"进分支返回404 不return就错误了,一次请求会响应两次
        if parsed.path != "/todos":
            self.send_json(404, {"error": "接口不存在"})
            return

        # keep_blank_values=True 用于捕获 ?q= 这种传了参数名但值为空的请求
        query_params = parse_qs(parsed.query, keep_blank_values=True)
        #判断有没有q,有q就进入分支,没有q就跳过分支执行最后两行
        if "q" in query_params:
            #取关键词 query_params["q"]是列表["sqlite"] [0]是第一个值 .strip()去首尾空白
            keyword = query_params["q"][0].strip()
            #关键词为空返回400
            if not keyword:
                self.send_json(400, {"error": "查询参数 q 不能为空"})
                return
            #调用db搜索,可能会返回字典列表
            todos = list_todos(keyword=keyword)
            #没有搜到就返回404
            if not todos:
                self.send_json(404, {"error": f"未找到包含 '{keyword}' 的待办"})
                return
            # 搜索到了返回200
            self.send_json(200, todos)
            return
        #没有q就执行最后两行 查全部
        todos = list_todos()
        self.send_json(200, todos)
    """
    处理POST/todos:接受客户端发来的JOSN,过五道安检门,全部通过就调create_todo入库,返回201和新增的那条代办
    """
    def do_POST(self):
        """处理 POST /todos 新增一条待办，格式错误时返回 400。"""
        #拆解路径
        parsed = urlparse(self.path)
        #判断路径是不是"/todos",如果不是就进入分支返回状态码404
        if parsed.path != "/todos":
            self.send_json(404, {"error": "接口不存在"})
            return
        #请求体是不是合法 UTF-8 JSON
        try:
            data = self.read_json_body()
        except ValueError as err:
            self.send_json(400, {"error": str(err)})
            return
        #判断json是不是字典,不是字典会进入分支
        if not isinstance(data, dict):
            self.send_json(400, {"error": "JSON 顶层必须是对象，例如 {\"title\": \"买牛奶\"}"})
            return
        """
        data.get("title"):从字典里取title的值 有->返回值  没有->None
        用.get()不用data["title"]:因为data["title"]在key不存在时会报错keyError;.get()不报错会返回none
        后面isinstance(title, str)是False,走400更安全
        """
        title = data.get("title")
        #先判断类型再判断内容 顺序调换会报错
        if not isinstance(title, str) or not title.strip():
            self.send_json(400, {"error": "title 必须是非空字符串"})
            return
        #done校验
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