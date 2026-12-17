import json

data = {"title": "中文"}

text = json.dumps(
    data,
    ensure_ascii=False,
)

print(text)