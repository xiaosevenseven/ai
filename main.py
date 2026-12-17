def parse_tags(raw_tags):
    # 列表负责保存顺序，集合负责判断是否重复。
    tags = []
    seen = set()

    for part in raw_tags.replace("，", ",").split(","):
        tag = part.strip().casefold()

        # 空标签不进入结果。
        if not tag:
            continue

        if tag not in seen:
            tags.append(tag)
            seen.add(tag)

    return tags


def add_document(documents, title, raw_tags):
    clean_title = title.strip()

    # 校验失败时，不修改文档列表。
    if not clean_title:
        return None

    document = {
        "id": len(documents) + 1,
        "title": clean_title,
        "tags": parse_tags(raw_tags),
    }

    # 这里有意修改调用者传入的列表。
    documents.append(document)

    return document


def search_documents(documents, keyword):
    keyword = keyword.strip().casefold()

    # 空字符串会包含在任意字符串中，所以需要提前处理。
    if not keyword:
        return []

    results = []

    for document in documents:
        matched = keyword in document["title"].casefold()

        # 标题没有匹配时，再检查标签。
        if not matched:
            for tag in document["tags"]:
                if keyword in tag:
                    matched = True
                    break

        # 一篇文档只在这里添加一次。
        if matched:
            results.append(document)

    return results


def get_statistics(documents):
    tag_counts = {}
    untagged_count = 0

    for document in documents:
        if not document["tags"]:
            untagged_count += 1

        for tag in document["tags"]:
            tag_counts[tag] = tag_counts.get(tag, 0) + 1

    return {
        "total": len(documents),
        "untagged": untagged_count,
        "tag_counts": tag_counts,
    }


def show_documents(documents):
    if not documents:
        print("没有可显示的文档。")
        return

    for document in documents:
        tags_text = ", ".join(document["tags"]) or "无标签"

        print(
            f'[{document["id"]}] '
            f'{document["title"]} | 标签：{tags_text}'
        )


def main():
    # 每次启动程序，都从空列表开始。
    documents = []

    print("文档信息管理器：本周版本仅在运行期间保存数据。")

    while True:
        print("\n1. 新增文档")
        print("2. 列出文档")
        print("3. 搜索文档")
        print("4. 查看统计")
        print("0. 退出")

        choice = input("请选择：").strip()

        if choice == "1":
            title = input("文档标题：")
            raw_tags = input("标签（用逗号分隔，可以留空）：")

            document = add_document(
                documents,
                title,
                raw_tags,
            )

            if document is None:
                print("新增失败：标题不能为空。")
            else:
                print(f'新增成功，ID = {document["id"]}')

        elif choice == "2":
            show_documents(documents)

        elif choice == "3":
            keyword = input("搜索词：").strip()

            if not keyword:
                print("请输入非空关键词。")
                continue

            results = search_documents(documents, keyword)

            print(f"找到 {len(results)} 篇文档。")
            show_documents(results)

        elif choice == "4":
            statistics = get_statistics(documents)

            print(f'文档总数：{statistics["total"]}')
            print(f'无标签文档数：{statistics["untagged"]}')

            for tag, count in statistics["tag_counts"].items():
                print(f"{tag}: {count}")

        elif choice == "0":
            print("已退出。")
            break

        else:
            print("无效选项，请输入 0、1、2、3 或 4。")


if __name__ == "__main__":
    main()