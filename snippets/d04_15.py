documents = [
    {
        "title": "Python 入门",
        "tags": ["python", "ai"],
    },
    {
        "title": "RAG 入门",
        "tags": ["rag", "ai"],
    },
]

counts = {}

for document in documents:
    for tag in document["tags"]:
        counts[tag] = counts.get(tag, 0) + 1

print(counts)
