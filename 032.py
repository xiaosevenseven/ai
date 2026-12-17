try:
    raise FileNotFoundError("示例文件不存在")
except FileNotFoundError:
    print("文件不存在，可以考虑首次初始化。")
except OSError:
    print("其他文件系统错误。")