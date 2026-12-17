from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
file_path = BASE_DIR / "practice_day2" / "hello.txt"

file_path.parent.mkdir(parents=True, exist_ok=True)
file_path.write_text("你好，Python！", encoding="utf-8")

print(file_path.exists())
print(file_path.is_file())
print(file_path.is_dir())