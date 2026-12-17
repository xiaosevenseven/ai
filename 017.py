import json

document = {
    "id": 1,
    "title": "Python 入门",
    "tags": ["python", "基础"],
}

json_text = json.dumps(
    document,
    ensure_ascii=False,
)

print(json_text)
print(type(json_text))