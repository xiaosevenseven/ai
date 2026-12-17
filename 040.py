class DataFormatError(ValueError):
    pass


try:
    raise DataFormatError("文档数据缺少标题。")
except DataFormatError as exc:
    print(f"数据格式问题：{exc}")