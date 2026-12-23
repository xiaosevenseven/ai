from collections.abc import AsyncIterator
from pathlib import Path

from fastapi import Request
from sqlalchemy import event
from sqlalchemy.engine import URL
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from .library_models import Base


def create_engine(path: Path) -> AsyncEngine:
    path = path.expanduser().resolve()
    path.parent.mkdir(parents=True, exist_ok=True)

    url = URL.create(
        "sqlite+aiosqlite",
        database=str(path),
    )

    engine = create_async_engine(
        url,
        echo=False,
        connect_args={"timeout": 5.0},
    )

    # 统一不同 Python/sqlite3 版本下的事务启动行为。
    @event.listens_for(engine.sync_engine, "connect")
    def disable_implicit_begin(connection, record):
        connection.isolation_level = None

    @event.listens_for(engine.sync_engine, "begin")
    def explicit_begin(connection):
        connection.exec_driver_sql("BEGIN")

    return engine


async def initialize_database(engine: AsyncEngine) -> None:
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)


def create_session_factory(engine: AsyncEngine):
    return async_sessionmaker(
        engine,
        expire_on_commit=False,
    )


async def get_session(
    request: Request,
) -> AsyncIterator[AsyncSession]:
    factory = request.app.state.session_factory

    async with factory() as session:
        yield session