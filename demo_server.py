import json
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit


DOCUMENTS = [
    {"id": 1, "title": "Python 入门", "tags": ["python"]},
    {"id": 2, "title": "Agent 开发", "tags": ["agent", "python"]},
    {"id": 3, "title": "HTTP 异步请求", "tags": ["http", "asyncio"]},
]


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def send_body(self, status: int, body: bytes) -> None:
        self.send_response(status)
        self.send_header(
            "Content-Type",
            "application/json; charset=utf-8",
        )
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()

        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            # 超时实验中，客户端可能已经主动断开连接。
            pass

    def send_json(self, status: int, data: object) -> None:
        body = json.dumps(
            data,
            ensure_ascii=False,
        ).encode("utf-8")

        self.send_body(status, body)

    def do_GET(self) -> None:
        url = urlsplit(self.path)
        params = parse_qs(url.query)

        if url.path == "/health":
            self.send_json(200, {"status": "ok"})
            return

        if url.path == "/slow":
            time.sleep(0.35)
            self.send_json(200, {"status": "ok"})
            return

        if url.path == "/invalid-json":
            self.send_body(200, b'{"id":')
            return

        if url.path == "/invalid-data":
            self.send_json(
                200,
                {
                    "id": "oops",
                    "title": "坏数据",
                    "tags": [],
                },
            )
            return

        if url.path == "/documents":
            keyword = params.get("keyword", [""])[0].lower()

            try:
                limit = int(params.get("limit", ["5"])[0])

                if not 1 <= limit <= 20:
                    raise ValueError

            except ValueError:
                self.send_json(
                    400,
                    {"error": "limit 必须是 1 到 20"},
                )
                return

            matches = [
                doc
                for doc in DOCUMENTS
                if keyword
                in (
                    doc["title"]
                    + " "
                    + " ".join(doc["tags"])
                ).lower()
            ]

            self.send_json(
                200,
                {
                    "items": matches[:limit],
                    "total": len(matches),
                },
            )
            return

        if url.path.startswith("/documents/"):
            try:
                document_id = int(
                    url.path.removeprefix("/documents/")
                )
            except ValueError:
                self.send_json(
                    400,
                    {"error": "文档 ID 必须是整数"},
                )
                return

            for doc in DOCUMENTS:
                if doc["id"] == document_id:
                    self.send_json(200, doc)
                    return

        self.send_json(
            404,
            {"error": "资源不存在"},
        )

    def do_POST(self) -> None:
        if self.path != "/echo":
            self.close_connection = True
            self.send_json(
                404,
                {"error": "资源不存在"},
            )
            return

        try:
            length = int(
                self.headers.get("Content-Length", "0")
            )

            if not 0 < length <= 65536:
                raise ValueError

            data = json.loads(
                self.rfile.read(length)
            )

            if not isinstance(data, dict):
                raise ValueError

        except (ValueError, UnicodeDecodeError):
            self.close_connection = True
            self.send_json(
                400,
                {
                    "error": (
                        "需要一个 JSON 对象，"
                        "大小不超过 64 KiB"
                    )
                },
            )
            return

        self.send_json(
            200,
            {"received": data},
        )

    def log_message(self, format, *args) -> None:
        # 减少实验时终端里的请求日志。
        pass


if __name__ == "__main__":
    with ThreadingHTTPServer(
        ("127.0.0.1", 8765),
        Handler,
    ) as server:
        print(
            "学习用 API 已启动："
            "http://127.0.0.1:8765"
        )

        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass