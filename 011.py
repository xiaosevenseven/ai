from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
file_path = BASE_DIR / "practice_day2" / "with_demo.txt"

file_path.parent.mkdir(parents=True, exist_ok=True)

# 离开 with 代码块时，文件会被关闭
with file_path.open("w", encoding="utf-8") as file:
    file.write("第一行\n")
    file.write("第二行\n")

print(file.closed)