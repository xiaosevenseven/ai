import json

json_text = """
{
  "id": 1,
  "title": "Python 入门",
  "tags": ["python", "基础"]
}
"""

document = json.loads(json_text)

print(type(document))
print(document["id"])
print(document["title"])
print(document["tags"])