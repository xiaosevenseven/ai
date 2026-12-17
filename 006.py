from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
file_path = BASE_DIR / "practice_day2" / "note.txt"

file_path.parent.mkdir(parents=True, exist_ok=True)

text = "今天开始学习文件读写。\n"

written = file_path.write_text(
    text,
    encoding="utf-8",
)

print(f"写入位置：{file_path}")
print(f"写入字符数：{written}")