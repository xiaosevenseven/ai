from typing import Annotated

from fastapi import FastAPI, Path, Query
from pydantic import BaseModel, ConfigDict, Field


app = FastAPI()


class PreviewRequest(BaseModel):
    model_config = ConfigDict(
        strict=True,
        extra="forbid",
        str_strip_whitespace=True,
    )

    title: str = Field(
        min_length=1,
        max_length=80,
    )

    tags: list[str] = Field(
        default_factory=list,
        max_length=5,
    )


# 固定路径放在同方法的动态路径之前。
@app.get("/documents/search")
async def search(
    keyword: Annotated[
        str,
        Query(
            min_length=1,
            max_length=40,
        ),
    ],
    limit: Annotated[
        int,
        Query(
            ge=1,
            le=20,
        ),
    ] = 5,
):
    return {
        "keyword": keyword,
        "limit": limit,
    }


@app.get("/documents/{document_id}")
async def detail(
    document_id: Annotated[
        int,
        Path(gt=0),
    ],
):
    return {
        "id": document_id,
        "title": f"文档 {document_id}",
    }


@app.post("/previews")
async def preview(body: PreviewRequest):
    return body