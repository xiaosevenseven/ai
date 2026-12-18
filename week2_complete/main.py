import logging
from pathlib import Path

if __package__:
    from . import console_ui, reporting
    from .document_manager import DocumentManager
    from .document_store import DataFormatError, DocumentStore
    from .logging_config import configure_logging
else:
    # 支持直接运行 python week2_complete/main.py。
    import console_ui
    import reporting
    from document_manager import DocumentManager
    from document_store import DataFormatError, DocumentStore
    from logging_config import configure_logging


BASE_DIR = Path(__file__).resolve().parent
logger = logging.getLogger(__name__)


def main():
    try:
        configure_logging(BASE_DIR / "logs")
    except OSError as exc:
        print(f"无法初始化日志，程序停止：{exc}")
        return 1

    try:
        store = DocumentStore(
            BASE_DIR / "data" / "documents.json"
        )
        manager = DocumentManager(store)

    except (DataFormatError, OSError) as exc:
        logger.exception("startup_failed")

        print(
            "加载失败，程序停止，"
            f"原数据文件未被覆盖：{exc}"
        )

        return 1

    report_path = (
        BASE_DIR / "data" / "documents.txt"
    )

    print(f"已加载 {len(manager.documents)} 篇文档。")

    while True:
        try:
            console_ui.show_menu()

            choice = input("请选择：").strip()

            if choice == "1":
                title = input("文档标题：")
                tags = input("标签（逗号分隔，可留空）：")

                document = manager.add(title, tags)

                print(
                    "新增并保存成功，"
                    f'ID = {document["id"]}'
                )

            elif choice == "2":
                console_ui.show_documents(
                    manager.documents,
                )

            elif choice == "3":
                keyword = input("搜索词：").strip()

                if not keyword:
                    raise ValueError("搜索词不能为空。")

                console_ui.show_documents(
                    manager.search(keyword),
                )

            elif choice == "4":
                console_ui.show_statistics(
                    manager.statistics(),
                )

            elif choice == "5":
                text = reporting.build_document_report(
                    manager.documents,
                )

                report_path.parent.mkdir(
                    parents=True,
                    exist_ok=True,
                )

                report_path.write_text(
                    text,
                    encoding="utf-8",
                )

                logger.info(
                    "report_exported count=%d",
                    len(manager.documents),
                )

                print(f"已导出：{report_path}")

            elif choice == "6":
                try:
                    text = report_path.read_text(
                        encoding="utf-8",
                    )
                except FileNotFoundError:
                    print(
                        "尚未导出文本清单，请先选择 5。"
                    )
                else:
                    print(text, end="")

            elif choice == "0":
                logger.info("app_stopped")
                return 0

            else:
                print("无效选项，请输入 0 到 6。")

        except ValueError as exc:
            logger.warning(
                "command_rejected error_type=%s",
                type(exc).__name__,
            )

            print(f"操作未完成：{exc}")

        except OSError as exc:
            logger.exception("command_io_failed")

            print(
                f"文件操作失败：{exc}。"
                "可以修复后重试，或输入 0 退出。"
            )

        except (EOFError, KeyboardInterrupt):
            logger.info("app_interrupted")

            print(
                "\n已结束，先前成功保存的文档已保留。"
            )

            return 0


if __name__ == "__main__":
    raise SystemExit(main())
