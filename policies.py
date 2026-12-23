import random
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

from pydantic import BaseModel, ConfigDict, Field


class Settings(BaseModel):
    model_config = ConfigDict(
        strict=True, extra="forbid", frozen=True, allow_inf_nan=False,
    )
    concurrency: int = Field(default=2, ge=1, le=20)            # 并发请求数量上限
    max_attempts: int = Field(default=3, ge=1, le=5)            # 最大请求尝试次数
    operation_timeout: float = Field(default=2.0, gt=0)    # 整次获取操作的时间预算
    min_interval: float = Field(default=0.05, ge=0)         # 请求开始的最小间隔
    backoff_base: float = Field(default=0.1, ge=0)          # 重试等待的基础值
    backoff_cap: float = Field(default=0.5, gt=0)           # 直属退避部分的上限


def retry_after_seconds(value: str | None) -> float | None:
    if value is None:
        return None
    value = value.strip()
    if value.isascii() and value.isdecimal():
        return float(value)
    try:
        target = parsedate_to_datetime(value)
    except (TypeError, ValueError, OverflowError):
        return None
    if target.tzinfo is None:
        return None
    return max(
        0.0,
        (target - datetime.now(timezone.utc)).total_seconds(),
    )


def retry_delay(
    attempt: int,
    settings: Settings,
    retry_after: str | None = None,
) -> float:
    ceiling = min(  # 指数曾长等待的上限
        settings.backoff_cap,
        settings.backoff_base * 2 ** (attempt - 1),
    )
    jitter = random.uniform(0.0, ceiling)
    server_delay = retry_after_seconds(retry_after)
    return jitter if server_delay is None else server_delay + jitter
