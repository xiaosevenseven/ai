class Counter:
    def __init__(self):
        self.value = 0

    def increment(self):
        self.value += 1

    def get_value(self):
        return self.value


first = Counter()
second = Counter()

first.increment()
first.increment()

assert first.get_value() == 2
assert second.get_value() == 0