import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory


SCHEMA = """
CREATE TABLE documents (
    id INTEGER PRIMARY KEY,
    source_key TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL CHECK(length(trim(title)) BETWEEN 1 AND 200),
    content TEXT NOT NULL
)
"""


def connect(path):
    # 关闭驱动的隐式 BEGIN，方便实验显式控制事务。
    connection = sqlite3.connect(path, isolation_level=None)

    # 查询结果支持 row["title"] 这样的按字段名访问。
    connection.row_factory = sqlite3.Row

    return connection


def main():
    # 使用临时目录，让这个实验可以反复运行。
    with TemporaryDirectory() as directory:
        path = Path(directory) / "lesson.db"

        with closing(connect(path)) as connection:
            connection.execute(SCHEMA)

            connection.execute("BEGIN")

            connection.execute(
                """
                INSERT INTO documents(source_key, title, content)
                VALUES (?, ?, ?)
                """,
                ("python-001", "Python 入门", "变量与函数"),
            )

            connection.execute("COMMIT")

        # 上面的连接已经关闭，这里创建一个全新的连接。
        with closing(connect(path)) as connection:
            row = connection.execute(
                "SELECT id, source_key, title FROM documents"
            ).fetchone()

            print("重新连接后：", dict(row))

            invalid_rows = [
                ("python-001", "重复编号", "内容"),
                ("python-002", None, "内容"),
                ("python-003", "   ", "内容"),
            ]

            for values in invalid_rows:
                try:
                    connection.execute(
                        """
                        INSERT INTO documents(source_key, title, content)
                        VALUES (?, ?, ?)
                        """,
                        values,
                    )
                except sqlite3.IntegrityError:
                    print("被约束拒绝：", values[0])

            count = connection.execute(
                "SELECT COUNT(*) FROM documents"
            ).fetchone()[0]

            assert count == 1


if __name__ == "__main__":
    main()