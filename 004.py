def count_tags(tags: list[str]) -> dict[str, int]:
    counts: dict[str, int] = {}

    for tag in tags:
        counts[tag] = counts.get(tag, 0) + 1

    return counts


print(count_tags(["python", "rag", "python"]))