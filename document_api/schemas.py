from typing import Annotated, Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)

from contracts import FetchResult


PositiveId = Annotated[
    int,
    Field(strict=True, gt=0),
]


class BatchRequest(BaseModel):
    model_config = ConfigDict(
        strict=True,
        extra="forbid",
    )

    document_ids: list[PositiveId] = Field(
        min_length=1,
        max_length=20,
    )

    @model_validator(mode="after")
    def no_duplicates(self) -> Self:
        if (
            len(set(self.document_ids))
            != len(self.document_ids)
        ):
            raise ValueError(
                "document_ids 不允许重复"
            )
        return self


class BatchResponse(BaseModel):
    items: list[FetchResult]
    success_count: int = Field(ge=0)
    failure_count: int = Field(ge=0)


class ErrorDetail(BaseModel):
    code: str
    message: str


class ValidationIssue(BaseModel):
    loc: list[str | int]
    code: str


class ErrorResponse(BaseModel):
    detail: ErrorDetail
    request_id: str
    issues: list[ValidationIssue] = Field(
        default_factory=list,
    )