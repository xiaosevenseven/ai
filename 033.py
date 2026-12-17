def normalize_keyword(keyword):
    cleaned = keyword.strip().casefold()

    if not cleaned:
        raise ValueError("搜索词不能为空。")

    return cleaned


try:
    keyword = normalize_keyword("   ")
except ValueError as exc:
    print(exc)