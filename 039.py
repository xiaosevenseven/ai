class MemoryStore:
    def __init__(self):
        self.data = []

    def load(self):
        return self.data.copy()

    def save(self, documents):
        self.data = documents.copy()


class SimpleManager:
    def __init__(self, store):
        self.store = store
        self.documents = store.load()

    def add_title(self, title):
        candidate = self.documents.copy()
        candidate.append(title)

        self.store.save(candidate)
        self.documents = candidate


store = MemoryStore()
manager = SimpleManager(store)

manager.add_title("Python 入门")

print(manager.documents)
print(store.load())