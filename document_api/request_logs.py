import asyncio
import json
import logging
from datetime import timezone, datetime
from time import perf_counter
from typing import TextIO
from uuid import uuid4

from starlette.types import ASGIApp, Message, Receive, Scope, Send

# 负责将日志记录格式化为 JSON
class RequestJsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        data = {
            "time": datetime.now(timezone.utc).isoformat(),
            "event": "http_request",
        }
        for key in (
                "request_id", "method", "route", "status",
                "app_ms", "body_finished", "error_type",
        ):
            data[key] = getattr(record, key, None)
        return json.dumps(data, ensure_ascii=False)

# 负责创建日志记录器
def make_logger(stream: TextIO | None = None) -> logging.Logger:
    # 每个应用实例创建一次；测试可以传入自己的 StringIO。
    logger = logging.getLogger(f"document_api.requests.{uuid4().hex}")
    logger.setLevel(logging.INFO)
    logger.propagate = False
    handler = logging.StreamHandler(stream)
    handler.setFormatter(RequestJsonFormatter())
    logger.addHandler(handler)
    return logger

# 负责在请求经过应用时记录相关信息
class RequestLogMiddleware:
    def __init__(self, app: ASGIApp, logger: logging.Logger):
        self.app = app
        self.logger = logger

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request_id = uuid4().hex    # 生成一个请求编号
        scope.setdefault("state", {},)["request_id"] = request_id   # 写入请求状态
        started = perf_counter()    # 记录开始时间
        status = None
        body_finished = False
        error_type = None

        async def send_with_id(
                message: Message,
        ) -> None:
            nonlocal status, body_finished
            if message["type"] == "http.response.start":
                status = message["status"]
                message = dict(message)
                headers = [
                    (key, value)
                    for key, value in message.get("headers", [])
                    if key.lower() != b"x-request-id"
                ]
                headers.append((b"x-request-id", request_id.encode("ascii")))
                message["headers"] = headers

            await send(message)
            if (
                    message["type"] == "http.response.body"
                    and not message.get("more_body", False)
            ):
                body_finished = True

        try:
            await self.app(scope, receive, send_with_id)
        except asyncio.CancelledError:
            error_type = "CancelledError"
            raise
        except Exception as exc:
            error_type = type(exc).__name__
            raise
        finally:
            route = getattr(scope.get("route"), "path", "<unresolved>")
            self.logger.info(
                "http_request",
                extra={
                    "request_id": request_id,           # 本次请求的编号
                    "method": scope.get("method"),      # 请求方法
                    "route": route,                     # 匹配的路由模版
                    "status": status,                   # 观察到的 HTTP 状态
                    "app_ms": round((perf_counter() - started) * 1000, 2),  # 应用处理耗时
                    "body_finished": body_finished,     # 是否发送完成最后一个正文时间
                    "error_type": error_type,           # 向外传播的异常类型
                },
            )