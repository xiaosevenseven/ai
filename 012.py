from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
file_path = BASE_DIR / "practice_day2" / "mode_read.txt"

file_path.parent.mkdir(parents=True, exist_ok=True)
file_path.write_text("已有内容", encoding="utf-8")

with file_path.open("r", encoding="utf-8") as file:
    content = file.read()

print(content)