import logging
from contextlib import asynccontextmanager
from uuid import uuid4

import httpx
from fastapi import FastAPI

from reliable_client import ReliableDocumentApi
from .config import AppConfig
from .task_queue import build_queue
from .job_routes import router as job_router
from .cache import DocumentCache, create_redis
from .database import create_engine, create_session_factory
from .errors import install_error_handlers
from .library_routes import router as library_router
from .note_routes import router as note_router
from .request_logs import RequestLogMiddleware, make_logger
from .routes import router


def create_app(
    *,
    config: AppConfig | None = None,
    transport: httpx.AsyncBaseTransport | None = None,
    logger: logging.Logger | None = None,
) -> RequestLogMiddleware:
    settings = config if config is not None else AppConfig()

    request_logger = logger if logger is not None else make_logger()

    @asynccontextmanager
    async def lifespan(api: FastAPI):
        engine = create_engine(settings.database_path)
        redis_client = None
        task_queue = None
        try:
            task_queue = build_queue(settings)
            api.state.task_queue = task_queue
            redis_client = create_redis(settings)
            api.state.document_cache = DocumentCache(
                redis_client, namespace=settings.cache_namespace,
                ttl_seconds=settings.cache_ttl, timeout_seconds=settings.cache_timeout,
                logger=request_logger,
            )
            api.state.session_factory = create_session_factory(engine)
            async with httpx.AsyncClient(
                base_url=str(settings.upstream_base_url),
                timeout=httpx.Timeout(1.0, read=settings.http_read_timeout),
                limits=httpx.Limits(
                    max_connections=settings.concurrency,
                    max_keepalive_connections=settings.concurrency,
                ),
                headers={"X-Demo-Run": uuid4().hex},
                follow_redirects=False,
                trust_env=False,
                transport=transport,
            ) as client:
                api.state.http_client = client
                api.state.document_api = ReliableDocumentApi(
                    client, settings.client_policy(),
                )
                try:
                    yield
                finally:
                    del api.state.document_api
                    del api.state.http_client
        finally:
            if hasattr(api.state, "task_queue"):
                del api.state.task_queue
            if task_queue is not None:
                task_queue.close()
            if hasattr(api.state, "session_factory"):
                del api.state.session_factory
            if hasattr(api.state, "document_cache"):
                del api.state.document_cache
            try:
                if redis_client is not None:
                    await redis_client.aclose()
            finally:
                await engine.dispose()

    api = FastAPI(
        title=settings.app_name,
        version="0.6.0",
        lifespan=lifespan,
        docs_url="/docs" if settings.docs_enabled else None,
        redoc_url=None,
        openapi_url="/openapi.json" if settings.docs_enabled else None,
    )

    @api.get("/health")
    async def health():
        return {"status": "ok"}

    install_error_handlers(api)
    api.include_router(router)
    api.include_router(library_router)
    api.include_router(note_router)
    api.include_router(job_router)

    return RequestLogMiddleware(api, request_logger)
