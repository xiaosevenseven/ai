from pydantic import BaseModel, ConfigDict, Field, ValidationError


class StrictDocument(BaseModel):
    model_config = ConfigDict(
        strict=True,
        extra="forbid",
    )

    id: int = Field(gt=0)
    title: str


for value in [3, "3", True, 3.5]:
    try:
        document = StrictDocument(
            id=value,
            title="Python",
        )
    except ValidationError:
        print(repr(value), "被拒绝")
    else:
        print(repr(value), "通过")