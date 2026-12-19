from pydantic import BaseModel, ConfigDict, Field


class RemoteDocument(BaseModel):
    model_config = ConfigDict(
        strict=True,
        extra="forbid",
        str_strip_whitespace=True,
    )

    id: int = Field(gt=0)
    title: str = Field(min_length=1)
    tags: list[str]