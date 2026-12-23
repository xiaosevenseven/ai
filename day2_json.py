from pydantic import ValidationError

from document_api.library_schemas import DocumentRead


document = DocumentRead(
    id=1,
    source_key="manual/python",
    title="Python",
    content="学习笔记",
    tags=["python"],
)

raw = document.model_dump_json().encode("utf-8")

restored = DocumentRead.model_validate_json(raw)

assert restored == document

print("JSON 往返：", restored.title)

for invalid in [
    b"not-json",
    b'{"id":1}',
]:
    try:
        DocumentRead.model_validate_json(invalid)

    except ValidationError:
        print("拒绝不符合契约的数据")


def key(namespace, document_id):
    return (
        f"{namespace}:document:v1:"
        f"{document_id}"
    )


print(key("docapi:week10:local", 1))
print(key("docapi:week10:test", 1))

assert (
    key("docapi:week10:local", 1)
    != key("docapi:week10:test", 1)
)