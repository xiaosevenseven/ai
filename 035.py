class Greeter:
    def __init__(self, name):
        self.name = name

    def greet(self):
        return f"你好，{self.name}"


first = Greeter("小明")
second = Greeter("小红")

print(first.greet())
print(second.greet())