import document_service
import tag_utils


def main():
    # 标签清理、去重和顺序。
    assert tag_utils.parse_tags(
        " Python, AI,python，RAG, ,ai "
    ) == [
        "python",
        "ai",
        "rag",
    ]

    # 空标签输入。
    assert tag_utils.parse_tags(" , ， ") == []

    documents = []

    # 空标题不能新增。
    assert document_service.add_document(
        documents,
        "   ",
        "python",
    ) is None

    assert documents == []

    first = document_service.add_document(
        documents,
        "  Python 入门  ",
        "Python,AI,python",
    )

    second = document_service.add_document(
        documents,
        "AI 工具",
        "ai，rag,AI",
    )

    third = document_service.add_document(
        documents,
        "无标签笔记",
        "",
    )

    assert first["id"] == 1
    assert first["title"] == "Python 入门"
    assert second["id"] == 2
    assert third["id"] == 3

    # 标题和标签同时匹配时，同一篇文档只出现一次。
    assert document_service.search_documents(
        documents,
        " PYTHON ",
    ) == [first]

    # 标签子串搜索。
    assert document_service.search_documents(
        documents,
        "RA",
    ) == [second]

    # 空搜索与不存在的关键词。
    assert document_service.search_documents(
        documents,
        "  ",
    ) == []

    assert document_service.search_documents(
        documents,
        "不存在",
    ) == []

    # 统计结果。
    assert document_service.get_statistics(documents) == {
        "total": 3,
        "untagged": 1,
        "tag_counts": {
            "python": 1,
            "ai": 2,
            "rag": 1,
        },
    }

    # 另一个调用者可以使用自己的独立列表。
    other_documents = []

    assert document_service.get_statistics(
        other_documents
    )["total"] == 0

    # 搜索和统计没有改变文档数量。
    assert len(documents) == 3

    print("第二周第 1 天：全部自检通过。")


if __name__ == "__main__":
    main()