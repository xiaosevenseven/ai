import logging
from contextlib import asynccontextmanager
from uuid import uuid4

import httpx
from fastapi import FastAPI

from document_api.config import AppConfig
from reliable_client import ReliableDocumentApi
from .errors import install_error_handlers
from .request_logs import RequestLogMiddleware, make_logger
from .routes import router

"""
应用启动
   ↓
创建 HTTP 客户端
   ↓
创建 ReliableDocumentApi
   ↓
保存到 app.state
   ↓
yield
   ↓
应用处理请求
   ↓
应用关闭
   ↓
清理应用状态
   ↓
退出 HTTP 客户端上下文
"""
def create_app(
        *,
        config: AppConfig | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
        logger: logging.Logger | None = None,
) -> RequestLogMiddleware:

    # 创建默认配置
    settings = (
        config
        if config is not None
        else AppConfig()
    )

    # 用来管理应用启动和结束时需要使用的资源
    @asynccontextmanager
    async def lifespan(api: FastAPI):
        async with httpx.AsyncClient(
            base_url=str(settings.upstream_base_url),   # 决定请求发往哪个服务
            timeout=httpx.Timeout(1.0, read=settings.http_read_timeout),    # 设置 HTTPX 各阶段超时参数，其中读取超市使用配置项
            limits=httpx.Limits(       # 设置连接吃的链接数量参数
                max_connections=settings.concurrency,
                max_keepalive_connections=settings.concurrency,
            ),
            headers={"X-Demo-Run": uuid4().hex},
            follow_redirects = False,
            trust_env = False,
            transport = transport,
        ) as client:    # 启动应用时创建 HTTPX 客户端
            api.state.http_client = client  # api.state 可以保存应用运行期间共享的对象
            api.state.document_api = ReliableDocumentApi(client, settings.client_policy())  # 创建业务客户端

            try:
                yield
            finally:
                del api.state.http_client
                del api.state.document_api



    api = FastAPI(
        title=settings.app_name,
        version="0.2.0",
        lifespan=lifespan,
        docs_url="/docs" if settings.docs_enabled else None,
        redoc_url=None,
        openapi_url="/openapi.json" if settings.docs_enabled else None,
    )

    @api.get("/health")
    async def health():
        return {"status": "ok"}

    # 注册异常组件和路由
    install_error_handlers(api)
    api.include_router(router)


    request_logger = logger if logger is not None else make_logger()
    return RequestLogMiddleware(api, request_logger)
