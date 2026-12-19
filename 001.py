def normalize_title(title: str) -> str:
    return title.strip()


result = normalize_title("  Python 入门  ")

print(result)