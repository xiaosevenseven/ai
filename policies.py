import random

from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

from pydantic import BaseModel, ConfigDict, Field


class Settings(BaseModel):
    model_config = ConfigDict(
        strict=True,
        extra="forbid",
        frozen=True,
        allow_inf_nan=False,
    )

    concurrency: int = Field(
        default=2,
        ge=1,
        le=20,
    )

    max_attempts: int = Field(
        default=3,
        ge=1,
        le=5,
    )

    operation_timeout: float = Field(
        default=2.0,
        gt=0,
    )

    min_interval: float = Field(
        default=0.05,
        ge=0,
    )

    backoff_base: float = Field(
        default=0.1,
        ge=0,
    )

    backoff_cap: float = Field(
        default=0.5,
        gt=0,
    )


def retry_after_seconds(
    value: str | None,
) -> float | None:
    if value is None:
        return None

    value = value.strip()

    # 标准中的秒数形式是 ASCII 非负整数。
    if value.isascii() and value.isdecimal():
        return float(value)

    try:
        target = parsedate_to_datetime(value)

    except (
        TypeError,
        ValueError,
        OverflowError,
    ):
        return None

    if target.tzinfo is None:
        return None

    remaining = (
        target - datetime.now(timezone.utc)
    ).total_seconds()

    # 日期已过去，则不需要再为该日期等待。
    return max(0.0, remaining)


def retry_delay(
    attempt: int,
    settings: Settings,
    retry_after: str | None = None,
) -> float:
    ceiling = min(
        settings.backoff_cap,
        settings.backoff_base
        * 2 ** (attempt - 1),
    )

    jitter = random.uniform(
        0.0,
        ceiling,
    )

    server_delay = retry_after_seconds(
        retry_after
    )

    if server_delay is None:
        return jitter

    return server_delay + jitter