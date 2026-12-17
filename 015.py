from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
file_path = BASE_DIR / "practice_day2" / "append_no_newline.txt"

file_path.parent.mkdir(parents=True, exist_ok=True)
file_path.write_text("第一条", encoding="utf-8")

with file_path.open("a", encoding="utf-8") as file:
    file.write("第二条")

print(file_path.read_text(encoding="utf-8"))