import httpx

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    ValidationError,
)


class Document(BaseModel):
    model_config = ConfigDict(
        strict=True,
        extra="forbid",
        str_strip_whitespace=True,
    )

    id: int = Field(gt=0)

    title: str = Field(min_length=1)

    tags: list[str]


class FetchResult(BaseModel):
    document_id: int

    attempts: int

    document: Document | None = None

    error: str | None = None


class ContractError(ValueError):
    def __init__(
        self,
        kind: str,
    ):
        super().__init__(kind)
        self.kind = kind


def parse_document(
    response: httpx.Response,
    expected_id: int,
) -> Document:
    response.raise_for_status()

    try:
        payload = response.json()

    except ValueError as exc:
        raise ContractError(
            "json"
        ) from exc

    try:
        document = Document.model_validate(
            payload
        )

    except ValidationError as exc:
        raise ContractError(
            "schema"
        ) from exc

    if document.id != expected_id:
        raise ContractError(
            "business"
        )

    return document