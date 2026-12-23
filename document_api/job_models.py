from sqlalchemy import (
    CheckConstraint,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from .library_models import Base


class SummaryJob(Base):
    __tablename__ = "summary_jobs"

    __table_args__ = (
        UniqueConstraint(
            "request_key",
            name="uq_job_request_key",
        ),
        CheckConstraint(
            "status IN ('pending','succeeded','failed')",
            name="ck_job_status",
        ),
        CheckConstraint(
            "max_chars BETWEEN 20 AND 500",
            name="ck_job_max_chars",
        ),
        CheckConstraint(
            "length(input_text) BETWEEN 1 AND 20000",
            name="ck_job_input",
        ),
    )

    # 服务端生成的任务编号
    id: Mapped[str] = mapped_column(
        String(32),
        primary_key=True,
    )

    # 客户端提供的幂等键
    request_key: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    # 提交时的文本快照
    input_text: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    # 处理参数
    max_chars: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    # 业务状态
    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    # 成功结果
    result: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # 业务失败代码
    error_code: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )