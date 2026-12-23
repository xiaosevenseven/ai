
from typing import Annotated, Self

from pydantic import Field, BaseModel, ConfigDict, model_validator

from contracts import FetchResult

PositiveId = Annotated[int, Field(gt=0)]


class BatchRequest(BaseModel):
    model_config = ConfigDict(
        strict=True,
        extra="forbid",
    )
    document_ids: list[PositiveId] = Field(min_length=1, max_length=20)

    @model_validator(mode="after")
    def no_duplicates(self) -> Self:
        if len(set(self.document_ids)) != len(self.document_ids):   # set([1,2,2,3]) == {1,2,3}
            raise ValueError("document_ids 不允许重复")
        return self

class BatchResponse(BaseModel):
    items: list[FetchResult]
    success_count: int = Field(ge=0)
    failure_count: int = Field(ge=0)



# 描述错误详情
class ErrorDetail(BaseModel):
    code: str
    message: str


# 描述参数验证错误
class ValidationIssue(BaseModel):
    loc: list[str | int]
    code: str


class ErrorResponse(BaseModel):
    detail: ErrorDetail     # 错误代码和说明
    request_id: str         # 请求编号
    issues: list[ValidationIssue] = Field(default_factory=list)     # 参数验证问题列表