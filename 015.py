from pydantic import BaseModel, ConfigDict, Field


class DocumentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str


class Document(DocumentCreate):
    id: int = Field(gt=0)


request = DocumentCreate(title="Python")

data = request.model_dump()
data["id"] = 1

document = Document.model_validate(data)

print(document)