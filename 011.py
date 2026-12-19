from typing import Any

from pydantic import (
    BaseModel,
    Field,
    ValidationError,
    field_validator,
)


class DocumentInput(BaseModel):
    title: str = Field(min_length=1, max_length=100)

    @field_validator("title", mode="before")
    @classmethod
    def clean_title(cls, value: Any) -> Any:
        if isinstance(value, str):
            return value.strip()

        return value


print(
    DocumentInput(title="  Python 入门  ").title
)

try:
    DocumentInput(title="   ")
except ValidationError:
    print("空白标题被拒绝")