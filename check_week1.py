from main import (
    add_document,
    get_statistics,
    parse_tags,
    search_documents,
)


# 1. 标签规范化、去重、兼容中英文逗号。
assert parse_tags(" Python, AI,python，RAG, ,ai ") == [
    "python",
    "ai",
    "rag",
]

# 2. 没有有效标签时，返回空列表。
assert parse_tags(" , ， ") == []

documents = []

# 3. 空标题不能新增。
assert add_document(documents, "   ", "python") is None
assert len(documents) == 0

# 4. 新增第一篇文档。
first = add_document(
    documents,
    "  Python 入门  ",
    "Python,AI,python",
)

assert first["id"] == 1
assert first["title"] == "Python 入门"
assert first["tags"] == ["python", "ai"]

# 5. 新增第二篇文档。
second = add_document(
    documents,
    "AI 工具",
    "ai，rag,AI",
)

assert second["id"] == 2
assert second["tags"] == ["ai", "rag"]

# 6. 允许没有标签。
third = add_document(
    documents,
    "无标签笔记",
    " , , ",
)

assert third["tags"] == []

# 7. 失败的新增不消耗 ID。
assert add_document(documents, " ", "") is None

fourth = add_document(
    documents,
    "第四篇",
    "",
)

assert fourth["id"] == 4

# 8. 搜索忽略大小写和两端空格。
assert search_documents(documents, "  PYTHON  ") == [first]

# 9. 可以通过标题或标签搜索。
assert search_documents(documents, "工具") == [second]
assert search_documents(documents, "RA") == [second]

# 10. 空搜索和无匹配搜索都返回空列表。
assert search_documents(documents, "   ") == []
assert search_documents(documents, "不存在的关键词") == []

# 11. 统计结果正确。
statistics = get_statistics(documents)

assert statistics == {
    "total": 4,
    "untagged": 2,
    "tag_counts": {
        "python": 1,
        "ai": 2,
        "rag": 1,
    },
}

# 12. 搜索和统计没有增加或删除原始文档。
assert len(documents) == 4

print("全部自检通过。")