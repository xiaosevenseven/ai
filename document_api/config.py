from pathlib import Path
from pydantic import AnyHttpUrl, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from policies import Settings


class AppConfig(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="DOCAPI_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="forbid",
        frozen=True,
        allow_inf_nan=False,
    )

    broker_url: str = "redis://127.0.0.1:6380/0"
    task_queue: str = Field(default="docapi.summary.week11", pattern=r"^[A-Za-z0-9_.-]+$")

    cache_enabled: bool = False
    redis_url: str = "redis://127.0.0.1:6379/0"
    cache_namespace: str = Field(default="docapi:week10:local", pattern=r"^[A-Za-z0-9:_-]+$")
    cache_ttl: int = Field(default=30, ge=1, le=600)
    cache_timeout: float = Field(default=0.15, gt=0, le=1)

    database_path: Path = Field(default=Path("data/library.db"))
    app_name: str = Field(default="文档聚合 API", min_length=1)
    upstream_base_url: AnyHttpUrl = Field(default="http://127.0.0.1:8766")
    docs_enabled: bool = True
    concurrency: int = Field(default=2, ge=1, le=20)
    max_attempts: int = Field(default=3, ge=1, le=5)
    operation_timeout: float = Field(default=2.0, gt=0)
    min_interval: float = Field(default=0.05, ge=0)
    http_read_timeout: float = Field(default=0.1, gt=0)

    def client_policy(self) -> Settings:
        return Settings(
            concurrency=self.concurrency,
            max_attempts=self.max_attempts,
            operation_timeout=self.operation_timeout,
            min_interval=self.min_interval,
        )
