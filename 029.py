def normalize_title(title):
    cleaned = title.strip()

    if not cleaned:
        raise ValueError("标题不能为空。")

    return cleaned


try:
    result = normalize_title("   ")
except ValueError as exc:
    print(f"无法新增文档：{exc}")
else:
    print(result)