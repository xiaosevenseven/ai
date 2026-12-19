from pydantic import BaseModel


class Document(BaseModel):
    id: int
    title: str


raw_data = {
    "id": 1,
    "title": "Python 入门",
}

document = Document.model_validate(raw_data)

print(type(document))
print(document.title)