from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class SummaryRequest(BaseModel):
    model_config = ConfigDict(
        strict=True,
        extra="forbid",
    )

    text: str = Field(
        min_length=1,
        max_length=20000,
    )

    max_chars: int = Field(
        default=80,
        ge=20,
        le=500,
    )


class JobRead(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
    )

    id: str

    # 任务有没有最终业务结果
    status: Literal[
        "pending",
        "succeeded",
        "failed",
    ]

    result: str | None
    error_code: str | None


class Submission(BaseModel):
    job: JobRead

    # 这次请求的消息发布操作是什么情况
    dispatch: Literal[
        "sent",
        "unconfirmed",
        "not_needed",
    ]