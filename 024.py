document = {
    "id": 1,
    "title": "Python 入门",
}

# 读取可能不存在的字段时，使用 .get()：
print(document.get("source"))
print(document.get("source", "未知来源"))