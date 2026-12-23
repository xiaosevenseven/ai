import asyncio
from pathlib import Path
from tempfile import TemporaryDirectory

from sqlalchemy import func, select

from document_api.database import (
    create_engine,
    create_session_factory,
    initialize_database,
)
from document_api.library_models import LibraryDocument


async def main(path):
    engine = create_engine(path)

    try:
        await initialize_database(engine)
        factory = create_session_factory(engine)

        async with factory() as session:
            async with session.begin():
                document = LibraryDocument(
                    source_key="orm-001",
                    title="ORM 入门",
                    content="把 Python 对象映射到数据库行",
                    tags=["sql"],
                )

                session.add(document)

                await session.flush()

                print("flush 后已分配 ID：", document.id)

                # 使用另一个独立会话观察尚未提交的数据。
                async with factory() as observer:
                    before_commit = await observer.scalar(
                        select(func.count()).select_from(
                            LibraryDocument
                        )
                    )

                    print(
                        "提交前，另一会话看见：",
                        before_commit,
                    )

                    assert before_commit == 0

            # 离开 session.begin() 且没有异常，事务已提交。
            saved_id = document.id

        # 再创建新会话读取已提交结果。
        async with factory() as session:
            saved = await session.get(
                LibraryDocument,
                saved_id,
            )

            assert saved is not None

            print(
                "提交后，新会话读到：",
                saved.title,
                saved.tags,
            )

    finally:
        await engine.dispose()


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        asyncio.run(
            main(Path(directory) / "orm.db")
        )