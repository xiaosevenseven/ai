from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
file_path = BASE_DIR / "practice_day2" / "mode_append.txt"

file_path.parent.mkdir(parents=True, exist_ok=True)

# 先建立确定的初始内容，便于重复运行这个 demo。
file_path.write_text("第一条\n", encoding="utf-8")

with file_path.open("a", encoding="utf-8") as file:
    file.write("第二条\n")
    file.write("第三条\n")

print(file_path.read_text(encoding="utf-8"), end="")