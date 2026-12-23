from pathlib import Path

from sqlalchemy import update

from .database import (
    create_engine,
    create_session_factory,
)
from .job_models import SummaryJob
from .summary_logic import (
    NoUsableText,
    summarize,
)

"""
读取输入快照
    ↓
结束读取事务
    ↓
执行计算
    ↓
开启新事务保存最终结果
"""

async def run_job(
    path: Path,
    job_id: str,
) -> str:
    engine = create_engine(path)

    try:
        factory = create_session_factory(engine)

        async with factory() as session:
            async with session.begin():
                job = await session.get(
                    SummaryJob,
                    job_id,
                )

                if (
                    job is None
                    or job.status != "pending"
                ):
                    return "ignored"

                text = job.input_text
                limit = job.max_chars

        # 计算发生在数据库事务之外。
        try:
            result = summarize(text, limit)

            changes = {
                "status": "succeeded",
                "result": result,
                "error_code": None,
            }

        except NoUsableText:
            changes = {
                "status": "failed",
                "result": None,
                "error_code": "empty_text",
            }

        async with factory() as session:
            async with session.begin():
                changed = await session.execute(
                    update(SummaryJob)
                    .where(
                        SummaryJob.id == job_id,
                        SummaryJob.status == "pending",
                    )
                    .values(**changes)
                )

                applied = changed.rowcount == 1

        if applied:
            return "applied"

        return "ignored"

    finally:
        await engine.dispose()