title: str = "Python 入门"
document_id: int = 1
enabled: bool = True

tags: list[str] = ["python", "基础"]
tag_counts: dict[str, int] = {
    "python": 2,
    "rag": 1,
}

print(title)
print(tags)
print(tag_counts)