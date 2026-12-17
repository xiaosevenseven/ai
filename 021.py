import json

data = {
    "id": 1,
    "title": "Python 入门",
    "tags": ["python", "基础"],
}

text = json.dumps(
    data,
    ensure_ascii=False,
    indent=2,
)

print(text)