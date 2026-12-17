def build_document_report(documents):
    lines = [
        "文档清单",
        f"文档总数：{len(documents)}",
        "",
    ]

    if not documents:
        lines.append("暂无文档。")

    for document in documents:
        tags_text = ", ".join(document["tags"]) or "无标签"

        line = (
            f'[{document["id"]}] '
            f'{document["title"]} | 标签：{tags_text}'
        )

        lines.append(line)

    return "\n".join(lines) + "\n"