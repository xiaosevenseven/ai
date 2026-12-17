from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
file_path = BASE_DIR / "practice_day2" / "overwrite.txt"

file_path.parent.mkdir(parents=True, exist_ok=True)

file_path.write_text("第一版内容", encoding="utf-8")
# 覆盖内容
file_path.write_text("第二版内容", encoding="utf-8")

result = file_path.read_text(encoding="utf-8")

print(result)