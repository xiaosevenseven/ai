class BadManager:
    documents = []


first = BadManager()
second = BadManager()

first.documents.append("Python 入门")

print(second.documents)