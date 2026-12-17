from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
file_path = BASE_DIR / "practice_day2" / "mode_write.txt"

file_path.parent.mkdir(parents=True, exist_ok=True)
file_path.write_text("原来的内容", encoding="utf-8")

with file_path.open("w", encoding="utf-8") as file:
    pass

content = file_path.read_text(encoding="utf-8")

print(repr(content))