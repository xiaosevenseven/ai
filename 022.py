import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
file_path = BASE_DIR / "practice_day3" / "document.json"

file_path.parent.mkdir(
    parents=True,
    exist_ok=True,
)

document = {
    "id": 1,
    "title": "Python 入门",
    "tags": ["python", "基础"],
}

json_text = json.dumps(
    document,
    ensure_ascii=False,
    indent=2,
)

file_path.write_text(
    json_text,
    encoding="utf-8",
)

loaded_text = file_path.read_text(
    encoding="utf-8",
)

restored = json.loads(loaded_text)

assert restored == document

print(restored["title"])