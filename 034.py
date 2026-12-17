

class Document:
    def __init__(self, title):
        self.title = title.strip()
        self.tags = []

    def add_tag(self, tag):
        cleaned = tag.strip().casefold()

        if cleaned and cleaned not in self.tags:
            self.tags.append(cleaned)

    def describe(self):
        return f"标题：{self.title}, 标签数：{len(self.tags)}"


document = Document("  Python 入门  ")

document.add_tag("Python")
document.add_tag("基础")

print(document.title)
print(document.tags)
print(document.describe())