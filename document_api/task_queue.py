import asyncio

from celery import Celery
from kombu.exceptions import OperationalError

from .config import AppConfig


TASK_NAME = "summary.run"


def build_queue(
    settings: AppConfig,
) -> Celery:
    queue = Celery(
        "document_jobs",
        broker=settings.broker_url,
        include=["document_api.worker"],
    )

    queue.conf.update(
        task_default_queue=settings.task_queue,

        task_serializer="json",
        accept_content=["json"],

        # 最终业务结果由 SQLite 保存。
        task_ignore_result=True,

        # 尽量在执行结束后确认消息。
        task_acks_late=True,
        task_reject_on_worker_lost=True,

        worker_prefetch_multiplier=1,

        broker_connection_timeout=1,

        broker_transport_options={
            "socket_connect_timeout": 1,
            "socket_timeout": 1,
            "retry_on_timeout": False,
            "max_retries": 0,
        },

        task_publish_retry=False,
    )

    return queue


async def dispatch_job(
    queue: Celery,
    job_id: str,
    status: str,
) -> str:
    if status != "pending":
        return "not_needed"

    try:
        async with asyncio.timeout(2.0):
            await asyncio.to_thread(
                queue.send_task,
                TASK_NAME,
                args=[job_id],
                task_id=job_id,
                retry=False,
            )

        return "sent"

    except (OperationalError, OSError):
        return "unconfirmed"