from pydantic import BaseModel, ValidationError, field_validator


class EvenNumber(BaseModel):
    value: int

    @field_validator("value", mode="after")
    @classmethod
    def must_be_even(cls, value: int) -> int:
        if value % 2 != 0:
            raise ValueError("必须是偶数")

        return value


print(EvenNumber(value=4))

try:
    EvenNumber(value=3)
except ValidationError:
    print("奇数被拒绝")