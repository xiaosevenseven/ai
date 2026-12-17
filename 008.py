from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
file_path = BASE_DIR / "practice_day2" / "chinese.txt"

file_path.parent.mkdir(parents=True, exist_ok=True)

file_path.write_text(
    "中文标题：Python 入门",
    encoding="utf-8",
)

content = file_path.read_text(
    encoding="utf-8",
)

print(content)