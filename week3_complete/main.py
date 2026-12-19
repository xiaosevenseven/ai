import logging
from pathlib import Path
from uuid import uuid4

from pydantic import ValidationError

from log_config import configure_logging
from models import (
    Document,
    DocumentCreate,
    SearchRequest,
)
from service import DocumentManager
from store import DataFormatError, DocumentStore


# 获取当前 Python 文件所在目录的绝对路径
BASE_DIR = Path(__file__).resolve().parent
# 获取以当前模块名称命名的日志记录器：记录程序运行时发生了什么，以及由哪个模块记录
logger = logging.getLogger(__name__)


def show_documents(
    documents: list[Document],
) -> None:
    if not documents:
        print("没有匹配的文档。")

    for document in documents:
        tags = ", ".join(document.tags) or "无标签"

        print(
            f"[{document.id}] "
            f"{document.title} | 标签：{tags}"
        )


def report_text(
    documents: list[Document],
) -> str:
    lines = [
        "文档清单",
        f"文档总数：{len(documents)}",
        "",
    ]

    if not documents:
        lines.append("暂无文档。")

    for document in documents:
        tags = ", ".join(document.tags) or "无标签"

        lines.append(
            f"[{document.id}] "
            f"{document.title} | 标签：{tags}"
        )

    return "\n".join(lines) + "\n"


# 返回 0 表示程序正常退出
# 返回 1 表示程序遇到了启动失败的问题
def main() -> int:
    try:
        configure_logging(
            BASE_DIR / "logs" / "app.jsonl"
        )
    except OSError:
        print("无法创建日志文件，程序停止。")
        return 1

    # 生成一个唯一的启动流水号
    startup_id = uuid4().hex

    try:
        # 创建文档管理器
        manager = DocumentManager(
            # 创建存储对象
            DocumentStore(
                BASE_DIR / "data" / "documents.json"
            ),
            startup_id,
        )
    except (DataFormatError, OSError):
        logger.exception(
            "startup_failed",
            extra={
                "operation_id": startup_id,
            },
        )

        print(
            "数据加载失败，原文件未覆盖。"
            f"操作编号：{startup_id}"
        )

        return 1

    report_path = (
        BASE_DIR / "data" / "documents.txt"
    )

    print(
        f"已加载 {manager.statistics().total} 篇文档。"
    )

    while True:
        operation_id = uuid4().hex

        try:
            print(
                "\n1. 新增  2. 列出  3. 搜索  "
                "4. 统计  5. 导出  6. 预览  0. 退出"
            )

            choice = input("请选择：").strip()

            if choice == "0":
                return 0

            if choice == "1":
                title = input("标题：")

                tags = (
                    input("标签（逗号分隔）：")
                    .replace("，", ",")
                    .split(",")
                )

                add_request = DocumentCreate.model_validate({
                    "title": title,
                    "tags": tags,
                })

                document = manager.add(
                    add_request,
                    operation_id,
                )

                print(
                    "新增并保存成功，"
                    f"ID = {document.id}"
                )

            elif choice == "2":
                show_documents(
                    manager.list_documents()
                )

            elif choice == "3":
                search_request = SearchRequest(
                    keyword=input(
                        "搜索词（最多显示 10 条）："
                    )
                )

                results = manager.search(
                    search_request
                )

                print(
                    f"显示 {len(results)} 条结果，"
                    f"最多 {search_request.limit} 条。"
                )

                show_documents(results)

                logger.info(
                    "search_completed",
                    extra={
                        "operation_id": operation_id,
                        "count": len(results),
                    },
                )

            elif choice == "4":
                statistics = manager.statistics()

                print(
                    statistics.model_dump_json(
                        indent=2
                    )
                )

            elif choice == "5":
                report_path.parent.mkdir(
                    parents=True,
                    exist_ok=True,
                )

                report_path.write_text(
                    report_text(
                        manager.list_documents()
                    ),
                    encoding="utf-8",
                )

                print(f"已导出：{report_path}")

            elif choice == "6":
                try:
                    text = report_path.read_text(
                        encoding="utf-8"
                    )

                    print(text, end="")

                except FileNotFoundError:
                    print("请先导出清单。")

            else:
                print("无效选项。")

        except ValidationError as exc:
            # 如果用户输入错误，记录一条警告日志
            logger.warning(
                "validation_failed",
                extra={
                    "operation_id": operation_id,
                    "error_count": exc.error_count(),
                },
            )

            for error in exc.errors(
                include_input=False,    # 用户的原始输入
                include_context=False,  # 额外的错误上下文
                include_url=False,      # 错误说明网址
            ):
                location = ".".join(
                    str(part)
                    for part in error["loc"]
                ) or "$"

                print(
                    f"字段 {location}："
                    f"{error['type']}"
                )

        except (OSError, UnicodeError):
            logger.exception(
                "command_failed",
                extra={
                    "operation_id": operation_id,
                },
            )

            print(
                "文件操作失败，可重试。"
                f"操作编号：{operation_id}"
            )

        except (EOFError, KeyboardInterrupt):
            print("\n已退出。")
            return 0


if __name__ == "__main__":
    raise SystemExit(main())