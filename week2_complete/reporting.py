def build_document_report(documents):
    lines = [
        "文档清单",
        f"文档总数：{len(documents)}",
        "",
    ]

    if not documents:
        lines.append("暂无文档。")

    for document in documents:
        tags = ", ".join(document["tags"]) or "无标签"

        lines.append(
            f'[{document["id"]}] '
            f'{document["title"]} | 标签：{tags}'
        )

    return "\n".join(lines) + "\n"