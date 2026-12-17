from pathlib import Path

import reporting
import storage

BASE_DIR = Path(__file__).resolve().parent
REPORT_PATH = BASE_DIR / "data" / "documents.txt"

documents = [
    {
        "id": 1,
        "title": "Python 入门",
        "tags": ["python", "基础"],
    },
    {
        "id": 2,
        "title": "RAG 入门",
        "tags": ["rag", "ai"],
    },
]

report = reporting.build_document_report(documents)

saved_path = storage.save_text(
    REPORT_PATH,
    report,
)

print(f"已导出：{saved_path}")

loaded = storage.load_text(REPORT_PATH)

if loaded is None:
    print("没有找到文件。")
else:
    print("读取到的内容：")
    print(loaded, end="")