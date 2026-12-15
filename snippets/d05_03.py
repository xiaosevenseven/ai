def normalize_title(title):
    clean_title = title.strip()

    if not clean_title:
        return None

    return clean_title


print(normalize_title("  Python 入门  "))
print(normalize_title("   "))

