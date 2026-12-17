import json


class Document:
    def __init__(self, title):
        self.title = title
        self.tags = []

    def to_dict(self):
        return {
            "title": self.title,
            "tags": self.tags,
        }


document = Document("Python 入门")
document.tags.append("python")

text = json.dumps(
    document.to_dict(),
    ensure_ascii=False,
)

print(text)