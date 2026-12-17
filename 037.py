class DocumentManager:
    def __init__(self):
        self.documents = []


first = DocumentManager()
second = DocumentManager()

first.documents.append("Python 入门")

print(first.documents)
print(second.documents)