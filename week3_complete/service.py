import logging

from models import (
    Document,
    DocumentCreate,
    DocumentStats,
    SearchRequest,
)
from store import DocumentStore


logger = logging.getLogger(__name__)


class DocumentManager:
    def __init__(
        self,
        store: DocumentStore,
        operation_id: str = "startup",
    ) -> None:
        # 将存储对象保存到管理器中，以后新增文档时还需要调用他来保存文件
        self._store = store
        # 读取磁盘数据，并将返回的文档列表保存在内存中
        self._documents = store.load(operation_id)

    def list_documents(self) -> list[Document]:
        return [
            document.model_copy(deep=True)
            for document in self._documents
        ]

    def add(
        self,
        request: DocumentCreate,
        operation_id: str,
    ) -> Document:
        # 为什么要调用以下方法：因为如果调用 request.tags.append(123) 则会绕过字段赋值校验
        # 根据规则重新校验字段并构造模型
        request = DocumentCreate.model_validate(
            # 将模型转为字典
            request.model_dump(warnings=False)  # 关闭这个序列化时的警告提示
        )

        # 自动生成下一篇文档的 ID
        next_id = 1

        for document in self._documents:
            if document.id >= next_id:
                next_id = document.id + 1

        # 将新增文档转为正式文档
        data = request.model_dump()
        data["id"] = next_id

        document = Document.model_validate(data)

        candidate = self._documents.copy()
        candidate.append(document)

        self._store.save(
            candidate,
            operation_id,
        )

        self._documents = candidate

        logger.info(
            "document_added",
            extra={
                "operation_id": operation_id,
                "document_id": next_id,
            },
        )

        return document.model_copy(deep=True)

    def search(
        self,
        request: SearchRequest,
    ) -> list[Document]:
        request = SearchRequest.model_validate(
            request.model_dump(warnings=False)
        )

        results = []

        for document in self._documents:
            matched = (
                request.keyword
                in document.title.casefold()
            )

            if not matched:
                for tag in document.tags:
                    if request.keyword in tag:
                        matched = True
                        break

            if matched:
                results.append(
                    document.model_copy(deep=True)
                )

                if len(results) >= request.limit:
                    break

        return results

    def statistics(self) -> DocumentStats:
        counts: dict[str, int] = {}
        untagged = 0

        for document in self._documents:
            if not document.tags:
                untagged += 1

            for tag in document.tags:
                counts[tag] = counts.get(tag, 0) + 1

        return DocumentStats(
            total=len(self._documents),
            untagged=untagged,
            tag_counts=counts,
        )