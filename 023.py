raw_value = "abc"

try:
    number = int(raw_value)
    print(f"转换成功：{number}")
except ValueError as exc:
    print("请输入能够转换成整数的文本。")
    print(f"错误详情：{exc}")