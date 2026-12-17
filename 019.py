import json

json_text = """
[
  {"id": 1, "title": "Python 入门"},
  {"id": 2, "title": "RAG 入门"}
]
"""

documents = json.loads(json_text)

print(type(documents))
print(len(documents))
print(documents[0]["title"])