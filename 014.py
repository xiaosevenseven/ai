from typing import Self

from pydantic import (
    BaseModel,
    ValidationError,
    model_validator,
)


class Document(BaseModel):
    id: int
    title: str


class DocumentBatch(BaseModel):
    documents: list[Document]

    @model_validator(mode="after")
    def unique_ids(self) -> Self:
        seen: set[int] = set()

        for document in self.documents:
            if document.id in seen:
                raise ValueError("文档 ID 不能重复")

            seen.add(document.id)

        return self


try:
    DocumentBatch(documents=[
        Document(id=1, title="A"),
        Document(id=1, title="B"),
    ])
except ValidationError:
    print("重复 ID 被拒绝")