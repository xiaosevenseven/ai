from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
file_path = BASE_DIR / "practice_day2" / "read_demo.txt"

file_path.parent.mkdir(parents=True, exist_ok=True)

file_path.write_text(
    "第一行\n第二行\n",
    encoding="utf-8",
)

content = file_path.read_text(
    encoding="utf-8",
)

print(content, end="")


content = "第一行\n第二行\n"

print(repr(content))