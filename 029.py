original = {
    "title": "Python 入门",
    "tags": ["python"],
}

# 只能复制外层字段，内层字段还是共享的
copied = original.copy()

copied["title"] = "新的标题"
copied["tags"].append("rag")

print(original["title"])
print(original["tags"])