def bad_function():
    try:
        raise ValueError("真正的错误")
    finally:
        return "看起来成功了"


print(bad_function())