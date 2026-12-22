from typing import Annotated

from fastapi import (
    Depends,
    FastAPI,
    Path,
)


app = FastAPI()


class DocumentService:
    async def title(
        self,
        document_id: int,
    ) -> str:
        return f"文档 {document_id}"


def get_service() -> DocumentService:
    return DocumentService()


ServiceDep = Annotated[
    DocumentService,
    Depends(get_service),
]


@app.get("/documents/{document_id}")
async def detail(
    document_id: Annotated[
        int,
        Path(gt=0),
    ],
    service: ServiceDep,
):
    return {
        "id": document_id,
        "title": await service.title(
            document_id
        ),
    }