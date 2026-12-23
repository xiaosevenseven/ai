from contextlib import closing

from day1_sql import SCHEMA, connect


with closing(connect(":memory:")) as connection:
    connection.execute(SCHEMA)

    connection.executemany(
        """
        INSERT INTO documents(source_key, title, content)
        VALUES (?, ?, ?)
        """,
        [
            ("python-001", "Python 入门", "变量"),
            ("python-002", "Python 函数", "参数"),
            ("python-003", "Python 异步", "协程"),
            ("sql-001", "SQL 入门", "查询"),
        ],
    )

    # 查询一条记录。
    row = connection.execute(
        """
        SELECT id, title
        FROM documents
        WHERE source_key = ?
        """,
        ("python-002",),
    ).fetchone()

    print("单条查询：", dict(row))

    # 排序后分页：跳过第一条，取后面的两条。
    rows = connection.execute(
        """
        SELECT id, title
        FROM documents
        ORDER BY id ASC
        LIMIT ? OFFSET ?
        """,
        (2, 1),
    ).fetchall()

    print("分页：", [dict(row) for row in rows])

    # 更新。
    cursor = connection.execute(
        """
        UPDATE documents
        SET title = ?
        WHERE source_key = ?
        """,
        ("Python 函数：更新版", "python-002"),
    )

    print("更新行数：", cursor.rowcount)

    updated = connection.execute(
        "SELECT title FROM documents WHERE source_key = ?",
        ("python-002",),
    ).fetchone()

    assert updated["title"] == "Python 函数：更新版"

    # 参数化查询实验。
    suspicious_value = "python-001' OR 1=1 --"

    rows = connection.execute(
        "SELECT id FROM documents WHERE source_key = ?",
        (suspicious_value,),
    ).fetchall()

    print("可疑字符串的匹配数量：", len(rows))
    assert rows == []

    # 删除。
    cursor = connection.execute(
        "DELETE FROM documents WHERE source_key = ?",
        ("sql-001",),
    )

    print("删除行数：", cursor.rowcount)

    assert connection.execute(
        "SELECT COUNT(*) FROM documents"
    ).fetchone()[0] == 3