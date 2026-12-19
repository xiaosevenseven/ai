from pydantic import BaseModel, ConfigDict, Field


class Document(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    id: int = Field(gt=0)
    title: str


class DocumentBatch(BaseModel):
    documents: list[Document]


batch = DocumentBatch.model_validate({
    "documents": [
        {"id": 1, "title": "Python"},
        {"id": 2, "title": "RAG"},
    ]
})

print(type(batch.documents[0]))
print(batch.documents[0].title)