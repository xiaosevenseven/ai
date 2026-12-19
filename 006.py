from pydantic import BaseModel


class Document(BaseModel):
    id: int
    title: str
    tags: list[str]


document = Document(
    id=1,
    title="Python 入门",
    tags=["python", "基础"],
)

print(document.id)
print(document.title)
print(document.tags)