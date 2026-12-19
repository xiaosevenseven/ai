from pydantic import BaseModel, ValidationError


class LooseDocument(BaseModel):
    id: int


for value in [3, "3", True, 3.5]:
    try:
        document = LooseDocument(id=value)
    except ValidationError:
        print(repr(value), "被拒绝")
    else:
        print(repr(value), "转换为", document.id)