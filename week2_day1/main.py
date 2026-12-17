import console_ui
import document_service


def main():
    documents = []

    print("文档信息管理器：本版本仅在运行期间保存数据。")

    while True:
        console_ui.show_menu()

        choice = input("请选择：").strip()

        if choice == "1":
            title = input("文档标题：")
            raw_tags = input("标签（用逗号分隔，可以留空）：")

            document = document_service.add_document(
                documents,
                title,
                raw_tags,
            )

            if document is None:
                print("新增失败：标题不能为空。")
            else:
                print(f'新增成功，ID = {document["id"]}')

        elif choice == "2":
            console_ui.show_documents(documents)

        elif choice == "3":
            keyword = input("搜索词：").strip()

            if not keyword:
                print("请输入非空关键词。")
                continue

            results = document_service.search_documents(
                documents,
                keyword,
            )

            print(f"找到 {len(results)} 篇文档。")
            console_ui.show_documents(results)

        elif choice == "4":
            statistics = document_service.get_statistics(
                documents,
            )

            console_ui.show_statistics(statistics)

        elif choice == "0":
            print("已退出。")
            break

        else:
            print("无效选项，请输入 0、1、2、3 或 4。")


if __name__ == "__main__":
    main()