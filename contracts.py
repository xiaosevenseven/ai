import httpx
from pydantic import BaseModel, ConfigDict, Field, ValidationError


# 为什么要继承 BaseModel ？
# 因为继承后具有 Pydantic 的数据验证和序列化能力
class Document(BaseModel):
    model_config = ConfigDict(
        strict=True,                    # 严格检查字段类型
        extra="forbid",                 # 拒绝模型没有定义的额外字段
        str_strip_whitespace=True,      # 去掉字符串首尾空白
    )

    id: int = Field(ge=0)
    title: str = Field(min_length=1)
    tags: list[str]



# 定义一次请求的结果
class FetchResult(BaseModel):
    document_id: int
    attempts: int
    document: Document | None = None
    error: str | None = None


class ContractError(ValueError):
    def __init__(self, kind: str):
        super().__init__(kind)
        self.kind = kind


def parse_document(
        response: httpx.Response,   # HTTPX 得到的响应对象
        expected_id: int,           # 本次想获取的文档 ID
) -> Document:
    response.raise_for_status()     # 检查 HTTP 状态，成功时继续执行，错误时会抛出 HTTPStatusError

    try:
        payload = response.json()   # 将 JSON 响应转为 Python 数据
    except ValueError as exc:
        raise  ContractError("json") from exc

    try:
        document = Document.model_validate(payload)     # 检查数据是否符合定义的 Document
    except ValidationError as exc:
        raise ContractError("schema") from exc

    if document.id != expected_id:
        raise ContractError("business")     # 检查文档 ID：保证请求文档 ID 与 上游返回 ID 一致

    return document