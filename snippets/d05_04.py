def format_title(title, prefix="文档"):
    return f"{prefix}：{title}"


print(format_title("Python 入门"))
print(format_title("Python 入门", prefix="学习资料"))
