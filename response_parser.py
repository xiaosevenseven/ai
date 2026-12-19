import httpx
from pydantic import ValidationError

from schemas import RemoteDocument


class ResponseContractError(ValueError):
    def __init__(
        self,
        kind: str,
        message: str,
    ):
        super().__init__(message)
        self.kind = kind


def parse_document(
    response: httpx.Response,
    expected_id: int,
) -> RemoteDocument:
    # 第一步：HTTP 状态检查。
    response.raise_for_status()

    # 第二步：JSON 解析。
    try:
        payload = response.json()
    except ValueError as exc:
        raise ResponseContractError(
            "json",
            "响应不是有效 JSON",
        ) from exc

    # 第三步：字段结构和类型校验。
    try:
        document = RemoteDocument.model_validate(
            payload
        )
    except ValidationError as exc:
        raise ResponseContractError(
            "schema",
            "响应字段不符合约定",
        ) from exc

    # 第四步：业务规则校验。
    if document.id != expected_id:
        raise ResponseContractError(
            "business",
            "响应文档 ID 与请求不一致",
        )

    return document