import asyncio
from pathlib import Path
from tempfile import TemporaryDirectory

from alembic import command
from alembic.config import Config

from document_api.database import (
    create_engine,
    create_session_factory,
)
from document_api.job_models import SummaryJob
from document_api.job_runner import run_job


async def experiment(path):
    engine = create_engine(path)
    factory = create_session_factory(engine)

    job_id = "a" * 32

    try:
        async with factory() as session:
            async with session.begin():
                session.add(
                    SummaryJob(
                        id=job_id,
                        request_key="repeat-demo",
                        input_text=(
                            "重复消息可以再次计算，"
                            "但不要覆盖已终结结果。"
                        ),
                        max_chars=20,
                        status="pending",
                        result=None,
                        error_code=None,
                    )
                )

        outcomes = await asyncio.gather(
            run_job(path, job_id),
            run_job(path, job_id),
        )

        print(
            "两次处理结果：",
            outcomes,
        )

        assert sorted(outcomes) == [
            "applied",
            "ignored",
        ]

        async with factory() as session:
            job = await session.get(
                SummaryJob,
                job_id,
            )

            print(
                "数据库最终结果：",
                job.status,
                job.result,
            )

            assert job.status == "succeeded"

    finally:
        await engine.dispose()


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        path = Path(directory) / "repeat.db"

        config = Config("alembic.ini")
        config.attributes["database_path"] = path

        command.upgrade(config, "head")

        asyncio.run(experiment(path))