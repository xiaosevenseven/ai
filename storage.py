from pathlib import Path


def save_text(file_path, text):
    path = Path(file_path)

    # 写文件前，先创建父目录。
    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    # 覆盖保存本次文本。
    path.write_text(
        text,
        encoding="utf-8",
    )

    return path


def load_text(file_path):
    path = Path(file_path)

    # 普通情况下，尚未创建文件时返回 None。
    if not path.exists():
        return None

    return path.read_text(
        encoding="utf-8",
    )