from pathlib import Path

import console_ui
import document_service
import document_store
import reporting
import storage


BASE_DIR = Path(__file__).resolve().parent

DATA_PATH = BASE_DIR / "data" / "documents.json"
REPORT_PATH = BASE_DIR / "data" / "documents.txt"


def main():
    # 启动时，从 JSON 文件恢复文档列表。
    documents = document_store.load_documents(
        DATA_PATH,
    )

    print(f"已加载 {len(documents)} 篇文档。")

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
                # 保存完成后，才向用户报告保存成功。
                document_store.save_documents(
                    DATA_PATH,
                    documents,
                )

                print(
                    f'新增并保存成功，ID = {document["id"]}'
                )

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

        elif choice == "5":
            report = reporting.build_document_report(
                documents,
            )

            saved_path = storage.save_text(
                REPORT_PATH,
                report,
            )

            print(f"已导出：{saved_path}")

        elif choice == "6":
            report = storage.load_text(REPORT_PATH)

            if report is None:
                print("还没有导出文件，请先选择 5。")
            else:
                print("最近一次导出的文件内容：")
                print(report, end="")

        elif choice == "0":
            print("已退出。")
            break

        else:
            print("无效选项，请输入 0 到 6。")


if __name__ == "__main__":
    main()