from pydantic import Field, AnyHttpUrl
from pydantic_settings import SettingsConfigDict, BaseSettings

from policies import Settings

class AppConfig(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix='DOCAPI_',
        env_file='.env',
        env_file_encoding='utf-8',
        extra="forbid",
        frozen=True,
        allow_inf_nan=False,
    )

    app_name: str = Field(default="文档聚合 API", min_length=1)
    upstream_base_url: AnyHttpUrl = Field(default="http://127.0.0.1:8000")
    docs_enabled: bool = True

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

    http_read_timeout: float = Field(
        default=0.1,
        gt=0,
    )

    def client_policy(self) -> Settings:
        return Settings(
            concurrency=self.concurrency,
            max_attempts=self.max_attempts,
            operation_timeout=self.operation_timeout,
            min_interval=self.min_interval,
        )