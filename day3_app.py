from typing import Annotated

from fastapi import (
    FastAPI,
    HTTPException,
    Path,
)

from pydantic import BaseModel


app = FastAPI()


class PublicDocument(BaseModel):
    id: int
    title: str


@app.get(
    "/documents/{document_id}",
    response_model=PublicDocument,
)
async def detail(
    document_id: Annotated[
        int,
        Path(gt=0),
    ],
):
    if document_id != 1:
        raise HTTPException(
            status_code=404,
            detail={
                "code": "document_not_found",
                "message": "文档不存在",
            },
        )

    return {
        "id": 1,
        "title": "Python 入门",
        "internal_note": (
            "这条内部备注不应该返回给调用者"
        ),
    }


@app.get(
    "/broken-response",
    response_model=PublicDocument,
)
async def broken_response():
    # 故意返回错误结构，
    # 用来观察响应校验失败。
    return {
        "id": "bad",
    }