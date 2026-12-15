def find_by_exact_tag(documents, tag):
    tag = tag.strip().casefold()

    if not tag:
        return []

    results = []

    for document in documents:
        if tag in document["tags"]:
            results.append(document)

    return results


documents = [
    {
        "title": "AI 入门",
        "tags": ["ai"],
    },
    {
        "title": "付费工具",
        "tags": ["paid"],
    },
]

results = find_by_exact_tag(documents, "AI")

for document in results:
    print(document["title"])
