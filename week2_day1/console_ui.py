def show_menu():
    print("\n1. 新增文档")
    print("2. 列出文档")
    print("3. 搜索文档")
    print("4. 查看统计")
    print("0. 退出")


def show_documents(documents):
    if not documents:
        print("没有可显示的文档。")
        return

    for document in documents:
        print(format_document(document))

def show_statistics(statistics):
    print(f'文档总数：{statistics["total"]}')
    print(f'无标签文档数：{statistics["untagged"]}')

    for tag, count in statistics["tag_counts"].items():
        print(f"{tag}: {count}")


def format_document(document):
    tags_text = ", ".join(document["tags"]) or "无标签"

    return (
        f'[{document["id"]}] '
        f'{document["title"]} | 标签：{tags_text}'
    )