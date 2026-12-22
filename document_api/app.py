import logging

from contextlib import asynccontextmanager
from uuid import uuid4

import httpx

from fastapi import FastAPI

from reliable_client import (
    ReliableDocumentApi,
)

from .config import AppConfig

from .errors import (
    install_error_handlers,
)

from .request_logs import (
    RequestLogMiddleware,
    make_logger,
)

from .routes import router


def create_app(
    *,
    config: AppConfig | None = None,
    transport: (
        httpx.AsyncBaseTransport | None
    ) = None,
    logger: logging.Logger | None = None,
) -> RequestLogMiddleware:
    settings = (
        config
        if config is not None
        else AppConfig()
    )

    @asynccontextmanager
    async def lifespan(api: FastAPI):
        async with httpx.AsyncClient(
            base_url=str(
                settings.upstream_base_url
            ),

            timeout=httpx.Timeout(
                1.0,
                read=(
                    settings.http_read_timeout
                ),
            ),

            limits=httpx.Limits(
                max_connections=(
                    settings.concurrency
                ),
                max_keepalive_connections=(
                    settings.concurrency
                ),
            ),

            headers={
                "X-Demo-Run": uuid4().hex,
            },

            follow_redirects=False,
            trust_env=False,
            transport=transport,
        ) as client:
            api.state.http_client = client

            api.state.document_api = (
                ReliableDocumentApi(
                    client,
                    settings.client_policy(),
                )
            )

            try:
                yield

            finally:
                del api.state.document_api
                del api.state.http_client

    api = FastAPI(
        title=settings.app_name,
        version="0.2.0",
        lifespan=lifespan,

        docs_url=(
            "/docs"
            if settings.docs_enabled
            else None
        ),

        redoc_url=None,

        openapi_url=(
            "/openapi.json"
            if settings.docs_enabled
            else None
        ),
    )

    @api.get("/health")
    async def health():
        return {"status": "ok"}

    install_error_handlers(api)

    api.include_router(router)

    request_logger = (
        logger
        if logger is not None
        else make_logger()
    )

    return RequestLogMiddleware(
        api,
        request_logger,
    )