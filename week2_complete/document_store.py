import json
import logging
from pathlib import Path
from tempfile import TemporaryDirectory

logger = logging.getLogger(__name__)


class DataFormatError(ValueError):
    pass


def validate_documents(documents):
    if not isinstance(documents, list):
        raise DataFormatError("文档数据最外层必须是列表")

    seen_ids = set()

    for document in documents:
        if not isinstance(document, dict):
            raise DataFormatError("每篇文档必须是字典")

        doc_id = document.get("id")

        if (
                type(doc_id) is not int
                or doc_id <= 0
                or doc_id in seen_ids
        ):
            raise DataFormatError("文档 ID 必须是互不重复的正整数")

        seen_ids.add(doc_id)

        title = document.get("title")

        if not isinstance(title, str) or not title.strip():
            raise DataFormatError("文档标题必须是非空字符串")

        tags = document.get("tags")

        if not isinstance(tags, list):
            raise DataFormatError("tags 必须是列表")

        seen_tags = set()

        for tag in tags:
            if not isinstance(tag, str) or not tag.strip():
                raise DataFormatError("标签必须是非空字符串")

            seen_tags.add(tag)


class DocumentStore:
    def __init__(self, file_path):
        self.path = Path(file_path)

    def load(self):
        print("123")
        try:
            text = self.path.read_text(encoding="utf-8")
            print("text", text)
        except FileNotFoundError:
            logger.info("data_file_missing")
            return []
        except UnicodeDecodeError as exc:
            raise DataFormatError("数据文件必须使用 UTF-8 编码") from exc

        try:
            documents = json.loads(text)
        except json.JSONDecodeError as exc:
            message = (
                f"JSON 格式错误： 第 {exc.lineno} 行，"
                f"第 {exc.colno} 列"
            )
            raise DataFormatError(message) from exc
        print("documents", documents)
        validate_documents(documents)

        logger.info("documents_loaded count=%d", len(documents), )

        return documents

    def save(self, documents):
        validate_documents(documents)

        text = json.dumps(documents, ensure_ascii=False, indent=2)
        self.path.parent.mkdir(parents=True, exist_ok=True)

        with TemporaryDirectory(
                dir=self.path.parent,
                ignore_cleanup_errors=True,
        ) as directory:
            temporary_path = (Path(directory) / "documents.tmp")
            temporary_path.write_text(text + "\n", encoding="utf-8",)
            temporary_path.replace(self.path)

        logger.info("documents_saved count=%d", len(documents))