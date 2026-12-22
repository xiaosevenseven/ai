import asyncio
import json
import logging

from datetime import datetime, timezone
from time import perf_counter
from typing import TextIO
from uuid import uuid4

from starlette.types import (
    ASGIApp,
    Message,
    Receive,
    Scope,
    Send,
)


class RequestJsonFormatter(logging.Formatter):
    def format(
        self,
        record: logging.LogRecord,
    ) -> str:
        data = {
            "time": datetime.now(
                timezone.utc
            ).isoformat(),
            "event": "http_request",
        }

        for key in (
            "request_id",       # 本次入站请求的标识
            "method",           # HTTP 方法
            "route",            # 路由模版或固定占位符
            "status",           # 时机观察到的响应状态，尚未开始时可能为 null
            "app_ms",           # 本次 ASGI 应用调用的耗时
            "body_finished",    # 是否成功发送最后一个正文事件
            "error_type",       # 向外传播的异常类型
        ):
            data[key] = getattr(
                record,
                key,
                None,
            )

        return json.dumps(
            data,
            ensure_ascii=False,
        )


def make_logger(
    stream: TextIO | None = None,
) -> logging.Logger:
    # 每个应用实例创建一次。
    # 测试可以传入自己的 StringIO。
    logger = logging.getLogger(
        f"document_api.requests.{uuid4().hex}"
    )

    logger.setLevel(logging.INFO)
    logger.propagate = False

    handler = logging.StreamHandler(stream)
    handler.setFormatter(
        RequestJsonFormatter()
    )

    logger.addHandler(handler)

    return logger


class RequestLogMiddleware:
    def __init__(
        self,
        app: ASGIApp,
        logger: logging.Logger,
    ):
        self.app = app
        self.logger = logger

    async def __call__(
        self,
        scope: Scope,
        receive: Receive,
        send: Send,
    ) -> None:
        if scope["type"] != "http":
            await self.app(
                scope,
                receive,
                send,
            )
            return

        request_id = uuid4().hex

        scope.setdefault(
            "state",
            {},
        )["request_id"] = request_id

        started = perf_counter()

        status = None
        body_finished = False
        error_type = None

        async def send_with_id(
            message: Message,
        ) -> None:
            nonlocal status, body_finished

            if (
                message["type"]
                == "http.response.start"
            ):
                status = message["status"]

                message = dict(message)

                headers = [
                    (key, value)
                    for key, value
                    in message.get("headers", [])
                    if key.lower() != b"x-request-id"
                ]

                headers.append(
                    (
                        b"x-request-id",
                        request_id.encode("ascii"),
                    )
                )

                message["headers"] = headers

            await send(message)

            if (
                message["type"]
                == "http.response.body"
                and not message.get(
                    "more_body",
                    False,
                )
            ):
                body_finished = True

        try:
            await self.app(
                scope,
                receive,
                send_with_id,
            )

        except asyncio.CancelledError:
            error_type = "CancelledError"
            raise

        except Exception as exc:
            error_type = type(exc).__name__
            raise

        finally:
            route = getattr(
                scope.get("route"),
                "path",
                "<unresolved>",
            )

            self.logger.info(
                "http_request",
                extra={
                    "request_id": request_id,
                    "method": scope.get("method"),
                    "route": route,
                    "status": status,
                    "app_ms": round(
                        (
                            perf_counter()
                            - started
                        ) * 1000,
                        2,
                    ),
                    "body_finished": body_finished,
                    "error_type": error_type,
                },
            )