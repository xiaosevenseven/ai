import sqlite3
from contextlib import closing

from day1_sql import SCHEMA, connect


INSERT = """
INSERT INTO documents(source_key, title, content)
VALUES (?, ?, ?)
"""


with closing(connect(":memory:")) as connection:
    connection.execute(SCHEMA)

    # 先准备一条已经存在的记录。
    connection.execute(
        INSERT,
        ("existing", "已有文档", "原始内容"),
    )

    connection.execute("BEGIN")

    try:
        # 第一条本来可以成功。
        connection.execute(
            INSERT,
            ("new-a", "新文档 A", "内容"),
        )

        # 第二条违反唯一约束。
        connection.execute(
            INSERT,
            ("existing", "重复编号", "内容"),
        )

        connection.execute("COMMIT")

    except sqlite3.IntegrityError:
        connection.execute("ROLLBACK")
        print("整批回滚")

    count = connection.execute(
        "SELECT COUNT(*) FROM documents WHERE source_key = ?",
        ("new-a",),
    ).fetchone()[0]

    print("第一条新文档的数量：", count)
    assert count == 0

    # 再演示一批全部成功的操作。
    connection.execute("BEGIN")

    connection.execute(
        INSERT,
        ("new-b", "新文档 B", "内容"),
    )

    connection.execute(
        INSERT,
        ("new-c", "新文档 C", "内容"),
    )

    connection.execute("COMMIT")

    assert connection.execute(
        "SELECT COUNT(*) FROM documents"
    ).fetchone()[0] == 3

    # 查看数据库如何执行按 source_key 查询。
    plan = connection.execute(
        """
        EXPLAIN QUERY PLAN
        SELECT id FROM documents WHERE source_key = ?
        """,
        ("existing",),
    ).fetchall()

    for row in plan:
        print("查询计划：", row["detail"])