from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
file_path = BASE_DIR / "practice_day2" / "empty.txt"

file_path.parent.mkdir(parents=True, exist_ok=True)
file_path.write_text("", encoding="utf-8")

content = file_path.read_text(encoding="utf-8")

print(file_path.exists())
print(content == "")
print(len(content))