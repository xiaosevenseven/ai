from sqlalchemy import (
    CheckConstraint,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


# 它为 ORM 模型提供了共同的声明基础
class Base(DeclarativeBase):
    pass


class LibraryDocument(Base):
    __tablename__ = "library_documents"

    __table_args__ = (
        UniqueConstraint(
            "source_key",
            name="uq_library_source_key",
        ),
        CheckConstraint(
            "length(source_key) BETWEEN 1 AND 100 "
            "AND length(trim(source_key)) > 0",
            name="ck_library_source_key",
        ),
        CheckConstraint(
            "length(title) BETWEEN 1 AND 200 "
            "AND length(trim(title)) > 0",
            name="ck_library_title",
        ),
        CheckConstraint(
            "length(content) BETWEEN 1 AND 20000",
            name="ck_library_content",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    source_key: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    tags: Mapped[list[str]] = mapped_column(
        JSON,
        nullable=False,
        default=list,
    )