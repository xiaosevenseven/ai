documents = [
    {"id": 1, "title": "Python 入门"},
    {"id": 2, "title": "RAG 入门"},
    {"id": 3, "title": "Python 文件操作"},
]

keyword = "python"
results = []

for document in documents:
    normalized_title = document["title"].casefold()

    if keyword in normalized_title:
        results.append(document)

for document in results:
    print(document["title"])
