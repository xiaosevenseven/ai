def find_title(
    titles: list[str],
    keyword: str,
) -> str | None:
    for title in titles:
        if keyword in title:
            return title

    return None


result = find_title(
    ["Python 入门", "RAG 入门"],
    "Java",
)

if result is None:
    print("没有找到")
else:
    print(result.upper())