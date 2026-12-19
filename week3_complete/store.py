import json
import logging
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from pydantic import ValidationError

from models import Document, DocumentBatch


logger = logging.getLogger(__name__)


class DataFormatError(ValueError):
    pass


class DocumentStore:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    def load(
        self,
        operation_id: str = "startup",
    ) -> list[Document]:
        try:
            text = self.path.read_text(
                encoding="utf-8",
            )
        except FileNotFoundError:
            logger.info(
                "data_file_missing",
                extra={
                    "operation_id": operation_id,
                },
            )
            return []
        except UnicodeDecodeError as exc:
            raise DataFormatError(
                "数据文件不是 UTF-8 文本。"
            ) from exc

        try:
            raw = json.loads(text)

            # 将普通列表中的字典转为 Document 模型，并检查整批 ID 是否互相冲突
            batch = DocumentBatch.model_validate({
                "documents": raw,
            })

        except (
            json.JSONDecodeError,
            ValidationError,
        ) as exc:
            raise DataFormatError(
                "JSON 格式或文档结构不符合约定。"
            ) from exc

        logger.info(
            "documents_loaded",
            extra={
                "operation_id": operation_id,
                "count": len(batch.documents),
            },
        )

        return batch.documents

    def save(
        self,
        documents: list[Document],
        operation_id: str = "-",
    ) -> None:
        started = perf_counter()

        raw = [
            document.model_dump(warnings=False)
            for document in documents
        ]

        batch = DocumentBatch.model_validate({
            "documents": raw,
        })

        payload = [
            document.model_dump(mode="json")
            for document in batch.documents
        ]

        text = json.dumps(
            payload,
            ensure_ascii=False,
            indent=2,
        )

        self.path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        with TemporaryDirectory(
            dir=self.path.parent,
            ignore_cleanup_errors=True,
        ) as directory:
            # 为什么使用临时目录保存文件？原有文件在写入过程中可能被截断，那么就会出现一份不完整的数据
            # 1. 保留原文件
            # 2. 创建临时目录
            # 3. 将完整的新数据写入临时文件
            # 4. 替换正式文件，清理临时目录
            temporary = (
                Path(directory) / "documents.tmp"
            )

            temporary.write_text(
                text + "\n",
                encoding="utf-8",
            )

            temporary.replace(self.path)

        logger.info(
            "documents_saved",
            extra={
                "operation_id": operation_id,
                "count": len(documents),
                "duration_ms": round(
                    (perf_counter() - started) * 1000,
                    2,
                ),
            },
        )