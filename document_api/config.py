from pydantic import Field, AnyHttpUrl
from pydantic_settings import BaseSettings, SettingsConfigDict

from policies import Settings

"""
配置优先级：
1.创建  AppConfiAppConfigAppC 时传入的显式参数
2. 系统环境变量
3. .env 文件中的值
4. 代码中的默认值
"""

class AppConfig(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="DOCAPI_",           # 环境变量使用统一前缀
        env_file='.env',                # 可以从当前工作目录的  .env 文件读取配置
        env_file_encoding="utf-8",
        extra="forbid",
        frozen=True,                    # 模型创建完成后，普通字段赋值会被禁止
        allow_inf_nan=False,
    )

    # 定义应用名称
    app_name: str = Field(
        default="文档聚合 API",
        min_length=1,
    )

    # 定义上游服务器地址
    upstream_base_url: AnyHttpUrl = Field(
        default="http://127.0.0.1:8000"
    )

    docs_enabled: bool = True
    concurrency: int = Field(default=2, ge=1, le=20)
    max_attempts: int = Field(default=3, ge=1, le=5)
    operation_timeout: float = Field(default=2.0, gt=0)
    min_interval: float = Field(default=0.05, ge=0)
    http_read_timeout: float = Field(default=0.1, gt=0)


    # 转为客户端参数
    def client_policy(self) -> Settings:
        return Settings(
            concurrency=self.concurrency,
            max_attempts=self.max_attempts,
            operation_timeout=self.operation_timeout,
            min_interval=self.min_interval,
        )