import asyncio

from sqlalchemy.exc import OperationalError

from .config import AppConfig
from .job_runner import run_job
from .task_queue import (
    TASK_NAME,
    build_queue,
)


# 这是独立 Worker 的入口。
# 配置在启动 Worker 时读取。
settings = AppConfig()

celery_app = build_queue(settings)


@celery_app.task(
    bind=True,
    name=TASK_NAME,
    max_retries=3,
)
def execute_summary(
    self,
    job_id: str,
):
    try:
        return asyncio.run(
            run_job(
                settings.database_path,
                job_id,
            )
        )

    except OperationalError as exc:
        raise self.retry(
            exc=exc,
            countdown=2 ** self.request.retries,
        )


@celery_app.task(
    bind=True,
    name="lesson.retry",
    max_retries=1,
)
def retry_demo(self):
    # 仅用于观察重试行为的教学任务。
    if self.request.retries == 0:
        raise self.retry(
            exc=RuntimeError(
                "temporary demo error"
            ),
            countdown=1,
        )

    return "retry finished"