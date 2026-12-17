from pathlib import Path

file_path = Path("data") / "reports" / "documents.txt"

# 最后一级名称，包含后缀
print(file_path.name)
# 和上面一样，但不包含后缀
print(file_path.stem)
# 最后一个后缀，包含点号
print(file_path.suffix)
# 父路径
print(file_path.parent)