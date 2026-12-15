def validate_title(title):
    if not title.strip():
        return False, "标题不能为空"

    return True, "标题有效"


success, message = validate_title("Python 入门")

print(success)
print(message)
