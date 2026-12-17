def validate_title(title):
    if not title.strip():
        raise ValueError("标题不能为空。")


def create_document(title):
    validate_title(title)

    return {
        "title": title.strip(),
    }


try:
    document = create_document("   ")
except ValueError as exc:
    print(f"界面提示：{exc}")