from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
file_path = BASE_DIR / "practice_day2" / "lines.txt"

file_path.parent.mkdir(parents=True, exist_ok=True)

file_path.write_text(
    "  第一行有缩进  \n第二行\n最后一行",
    encoding="utf-8",
)

with file_path.open("r", encoding="utf-8") as file:
    for line in file:
        print(repr(line))