from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    Path,
    Request,
)

from contracts import Document

from reliable_client import (
    ReliableDocumentApi,
)

from .errors import to_http_error

from .schemas import (
    BatchRequest,
    BatchResponse,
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


router = APIRouter(
    prefix="/api/v1",
    tags=["documents"],
    responses={
        code: {"model": ErrorResponse}
        for code in (
            404,
            422,
            500,
            502,
            503,
            504,
        )
    },
)


@router.get(
    "/documents/{document_id}",
    response_model=Document,
)
async def detail(
    document_id: Annotated[
        int,
        Path(gt=0),
    ],
    api: ApiDep,
):
    result = await api.fetch(document_id)

    if result.error is not None:
        raise to_http_error(result.error)

    if result.document is None:
        raise RuntimeError(
            "客户端返回了没有文档的成功结果"
        )

    return result.document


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