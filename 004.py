from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

folder = BASE_DIR / "practice_day2" / "nested"

# parents=True	上级目录不存在时，一起创建
# exist_ok=True	目标已经是一个目录时，不因此报错
folder.mkdir(parents=True, exist_ok=True)

# 这个路径目前是否存在
print(folder.exists())
# 	它是否是普通文件？
print(folder.is_dir())
# 	它是否是目录？
print(folder.is_file())