title = "Python 入门"
keyword = "PYTHON"

normalized_title = title.casefold()
normalized_keyword = keyword.casefold()

print(normalized_title)
print(normalized_keyword)
print(normalized_keyword in normalized_title)
