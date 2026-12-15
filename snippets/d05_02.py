def show_title(title):
    print(title.strip())


def clean_title(title):
    return title.strip()


result_a = show_title("  Python 入门  ")
result_b = clean_title("  RAG 入门  ")

print(result_a)
print(result_b)
