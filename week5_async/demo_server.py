import json
import threading
import time

from collections import defaultdict

from http.server import (
    BaseHTTPRequestHandler,
    ThreadingHTTPServer,
)

from urllib.parse import urlsplit


COUNTS = defaultdict(int)

LOCK = threading.Lock()


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def handle(self):
        try:
            super().handle()

        except (
            BrokenPipeError,
            ConnectionResetError,
        ):
            # 超时实验中，客户端可能断开连接。
            pass

    def reply(
        self,
        status,
        data,
        retry_after=None,
    ):
        body = json.dumps(
            data,
            ensure_ascii=False,
        ).encode("utf-8")

        self.send_response(status)

        self.send_header(
            "Content-Type",
            "application/json; charset=utf-8",
        )

        self.send_header(
            "Content-Length",
            str(len(body)),
        )

        if retry_after is not None:
            self.send_header(
                "Retry-After",
                retry_after,
            )

        self.end_headers()

        try:
            self.wfile.write(body)

        except (
            BrokenPipeError,
            ConnectionResetError,
        ):
            pass

    def do_GET(self):
        path = urlsplit(
            self.path
        ).path

        if not path.startswith(
            "/documents/"
        ):
            self.reply(
                404,
                {"error": "missing"},
            )
            return

        try:
            document_id = int(
                path.removeprefix(
                    "/documents/"
                )
            )

        except ValueError:
            self.reply(
                400,
                {"error": "bad id"},
            )
            return

        run_id = self.headers.get(
            "X-Demo-Run",
            "default",
        )

        with LOCK:
            key = (
                run_id,
                document_id,
            )

            COUNTS[key] += 1

            count = COUNTS[key]

        if document_id == 2 and count <= 2:
            self.reply(
                503,
                {"error": "try later"},
            )

        elif document_id == 3:
            self.reply(
                429,
                {"error": "slow down"},
                retry_after="5",
            )

        elif document_id == 4:
            time.sleep(0.4)

            self.reply(
                200,
                {
                    "id": 4,
                    "title": "慢文档",
                    "tags": [],
                },
            )

        elif document_id == 5:
            self.reply(
                200,
                {
                    "id": "bad",
                    "title": "坏数据",
                    "tags": [],
                },
            )

        elif document_id == 6:
            self.reply(
                200,
                {
                    "id": 60,
                    "title": "错文档",
                    "tags": [],
                },
            )

        elif document_id in (1, 2):
            self.reply(
                200,
                {
                    "id": document_id,
                    "title": f"文档 {document_id}",
                    "tags": [],
                },
            )

        else:
            self.reply(
                404,
                {"error": "missing"},
            )

    def log_message(
        self,
        format,
        *args,
    ):
        pass


if __name__ == "__main__":
    with ThreadingHTTPServer(
        ("127.0.0.1", 8766),
        Handler,
    ) as server:
        print(
            "第五周学习 API："
            "http://127.0.0.1:8766"
        )

        try:
            server.serve_forever()

        except KeyboardInterrupt:
            pass