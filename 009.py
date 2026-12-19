from pydantic import BaseModel, Field, ValidationError


class Document(BaseModel):
    id: int = Field(gt=0)
    title: str = Field(min_length=1, max_length=100)
    tags: list[str] = Field(default_factory=list, max_length=10)


document = Document(
    id=1,
    title="Python 入门",
)

print(document.tags)

try:
    Document(id=0, title="")
except ValidationError as exc:
    for error in exc.errors():
        print(error["loc"], error["type"])