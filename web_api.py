from contextlib import asynccontextmanager

from typing import Annotated

from uuid import uuid4

import httpx

from fastapi import (
    APIRouter,
    Depends,
    FastAPI,
    HTTPException,
    Path,
    Request,
)

from contracts import Document

from policies import Settings

from reliable_client import ReliableDocumentApi

from web_models import (
    BatchRequest,
    BatchResponse,
    ErrorDetail,
    ErrorResponse,
)


async def get_document_api(
    request: Request,
) -> ReliableDocumentApi:
    return request.app.state.document_api


ApiDep = Annotated[
    ReliableDocumentApi,
    Depends(get_document_api),
]


def to_http_error(
    error: str,
) -> HTTPException:
    mapping = {
        "http_404": (
            404,
            "document_not_found",
            "文档不存在",
        ),
        "deadline": (
            504,
            "upstream_timeout",
            "获取文档超出时间预算",
        ),
        "http_timeout": (
            504,
            "upstream_timeout",
            "上游响应超时",
        ),
        "http_429": (
            503,
            "upstream_unavailable",
            "上游暂时繁忙",
        ),
        "http_503": (
            503,
            "upstream_unavailable",
            "上游暂时不可用",
        ),
    }

    status_code, code, message = mapping.get(
        error,
        (
            502,
            "upstream_failure",
            "暂时无法从上游获取有效文档",
        ),
    )

    detail = ErrorDetail(
        code=code,
        message=message,
    )

    return HTTPException(
        status_code=status_code,
        detail=detail.model_dump(),
    )


def create_app(
    *,
    base_url: str = (
        "http://127.0.0.1:8766"
    ),
    settings: Settings | None = None,
    transport: (
        httpx.AsyncBaseTransport | None
    ) = None,
) -> FastAPI:
    config = (
        settings
        if settings is not None
        else Settings()
    )

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        async with httpx.AsyncClient(
            base_url=base_url,

            timeout=httpx.Timeout(
                1.0,
                read=0.1,
            ),

            limits=httpx.Limits(
                max_connections=(
                    config.concurrency
                ),
                max_keepalive_connections=(
                    config.concurrency
                ),
            ),

            headers={
                "X-Demo-Run": uuid4().hex,
            },

            follow_redirects=False,

            trust_env=False,

            transport=transport,
        ) as client:
            app.state.http_client = client

            app.state.document_api = (
                ReliableDocumentApi(
                    client,
                    config,
                )
            )

            try:
                yield

            finally:
                del app.state.document_api

                del app.state.http_client

    app = FastAPI(
        title="文档聚合 API",
        version="0.1.0",
        lifespan=lifespan,
    )

    router = APIRouter(
        prefix="/api/v1",
        tags=["documents"],
    )

    @app.get("/health")
    async def health():
        return {
            "status": "ok",
        }

    @router.post(
        "/documents/batch",
        response_model=BatchResponse,
    )
    async def batch(
        body: BatchRequest,
        api: ApiDep,
    ):
        items = await api.fetch_many(
            body.document_ids
        )

        success_count = sum(
            item.document is not None
            and item.error is None
            for item in items
        )

        return BatchResponse(
            items=items,
            success_count=success_count,
            failure_count=(
                len(items) - success_count
            ),
        )

    @router.get(
        "/documents/{document_id}",
        response_model=Document,
        responses={
            code: {
                "model": ErrorResponse,
            }
            for code in (
                404,
                502,
                503,
                504,
            )
        },
    )
    async def detail(
        document_id: Annotated[
            int,
            Path(gt=0),
        ],
        api: ApiDep,
    ):
        result = await api.fetch(
            document_id
        )

        if result.error is not None:
            raise to_http_error(
                result.error
            )

        if result.document is None:
            raise RuntimeError(
                "客户端返回了没有文档的成功结果"
            )

        return result.document

    app.include_router(router)

    return app


app = create_app()