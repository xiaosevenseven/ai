original = {
    "title": "Python 入门",
    "tags": ["python"],
}

copied = original.copy()

copied["title"] = "新的标题"
copied["tags"].append("rag")

print(original["title"])
print(original["tags"])
