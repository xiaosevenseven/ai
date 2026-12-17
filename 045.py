from pathlib import Path
from tempfile import TemporaryDirectory

base = Path(__file__).resolve().parent / "practice_day6"
base.mkdir(parents=True, exist_ok=True)

target = base / "result.txt"
target.write_text("旧内容", encoding="utf-8")

with TemporaryDirectory(
    dir=base,
    ignore_cleanup_errors=True,
) as directory:
    temporary = Path(directory) / "result.tmp"
    temporary.write_text("新内容", encoding="utf-8")
    temporary.replace(target)

print(target.read_text(encoding="utf-8"))