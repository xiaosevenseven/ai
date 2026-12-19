from typing import Annotated, Any, Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)

# 单个标签的类型和长度规则
Tag = Annotated[
    str,
    Field(min_length=1, max_length=32),
]


# 新增文档时用户提交的数据
class DocumentCreate(BaseModel):
    model_config = ConfigDict(
        strict=True,                # 启动严格类型检查
        extra="forbid",             # 拒绝模型没有定义的额外字段
        validate_assignment=True,   # 创建对象后的字段重新赋值进行校验
        validate_default=True,      # 对默认值也进行校验
    )

    title: str = Field(
        min_length=1,
        max_length=100,
    )

    tags: list[Tag] = Field(
        default_factory=list,   # 每次创建新文档，都会在需要默认值时调用 list() 产生一个新的空列表
        max_length=10,
    )

    # 字段校验装饰器
    @field_validator("title", mode="before")
    @classmethod
    def clean_title(cls, value: Any) -> Any:
        if isinstance(value, str):
            return value.strip()

        return value

    @field_validator("tags", mode="before")
    @classmethod
    def clean_tags(cls, value: Any) -> Any:
        # 为什么 value 使用 Any ？ 因为此时还没有完成类型校验，传入的数据可能是 任意类型
        if not isinstance(value, list):
            return value

        result: list[Any] = []

        for item in value:
            if isinstance(item, str):
                item = item.strip().casefold()

                if not item or item in result:
                    continue

            result.append(item)

        return result

# 已经分配 ID 的完整文档
class Document(DocumentCreate):
    id: int = Field(gt=0)


# 多篇文档组成的集合
class DocumentBatch(BaseModel):
    model_config = ConfigDict(
        strict=True,
        extra="forbid",
    )

    documents: list[Document] = Field(
        default_factory=list,
    )

    @model_validator(mode="after")
    def unique_ids(self) -> Self:
        seen: set[int] = set()

        for document in self.documents:
            if document.id in seen:
                raise ValueError("文档 ID 不能重复。")

            seen.add(document.id)

        return self


# 请求搜索
class SearchRequest(BaseModel):
    model_config = ConfigDict(
        strict=True,
        extra="forbid",
        validate_assignment=True,
    )

    keyword: str = Field(
        min_length=1,
        max_length=100,
    )

    limit: int = Field(
        default=10,
        ge=1,
        le=50,
    )

    @field_validator("keyword", mode="before")
    @classmethod
    def clean_keyword(cls, value: Any) -> Any:
        if isinstance(value, str):
            return value.strip().casefold()

        return value


# 文档统计结果
class DocumentStats(BaseModel):
    model_config = ConfigDict(
        strict=True,
        extra="forbid",
    )

    total: int = Field(ge=0)
    untagged: int = Field(ge=0)

    tag_counts: dict[
        str,
        Annotated[int, Field(ge=0)],
    ]

    @model_validator(mode="after")
    def check_counts(self) -> Self:
        if self.untagged > self.total:
            raise ValueError(
                "无标签文档数不能超过总数。"
            )

        return self
