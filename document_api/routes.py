from typing import Annotated

from fastapi import APIRouter, Request, Depends, Path

from contracts import Document
from document_api.errors import to_http_error
from document_api.schemas import ErrorResponse, BatchRequest, BatchResponse
from reliable_client import ReliableDocumentApi

router = APIRouter(
    prefix="/api/v1",
    tags=["documents"],
    responses={     # 用于告诉 FastAPI 这组接口可能返回哪些额外的 HTTP 状态码，以及每种状态码对应的数据结构（主要展示在 OpenAPI 接口描述中）
        code: {
            "model": ErrorResponse
        }
        for code in (404, 422, 500, 502, 503, 504)
    }
)

async def get_document_api(request: Request) -> ReliableDocumentApi:
    """获取客户端对象"""
    return request.app.state.document_api


# 使用依赖注入: 当某个接口需要使用 ApiDep 时，先调用 get_document_api 把得到的对象传给接口函数
ApiDep = Annotated[
    ReliableDocumentApi,
    Depends(get_document_api),
]

@router.get("/documents/{document_id}", response_model=Document)    # FastAPI 根据 response_model=Document 处理响应数据。
async def detail(
        document_id: Annotated[int, Path(gt=0)],
        api: ApiDep
):
    result = await api.fetch(document_id)   # 调用客户端获取文档
    if result.error is not None:
        raise to_http_error(result.error)   # 如果获取失败，把客户端返回的错误类型转换成 HTTP 异常
    if result.document is None:
        raise RuntimeError("客户端返回了没有文档的成功结果")   # 这是对程序内部结果的一致性检查，成功结果应该包含文档
    return result.document


@router.post("/documents/batch", response_model=BatchResponse)
async  def batch(
        body: BatchRequest,
        api: ApiDep
):
    items = await api.fetch_many(body.document_ids)
    success_count = sum(
        item.document is not None
        and item.error is None
        for item in items
    )
    return BatchResponse(
        items=items,
        success_count=success_count,
        failure_count=len(items) - success_count,
    )