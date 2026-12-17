import json

import storage


def load_documents(file_path):
    text = storage.load_text(file_path)

    # 只有文件不存在，才视为第一次运行。
    if text is None:
        return []

    # 空文件、损坏 JSON 会在这里抛出错误。
    documents = json.loads(text)

    # 当前只进行最外层类型检查。
    if not isinstance(documents, list):
        raise ValueError(
            "文档数据的最外层必须是列表。"
        )

    return documents


def save_documents(file_path, documents):
    if not isinstance(documents, list):
        raise ValueError(
            "待保存的文档数据必须是列表。"
        )

    # 先完成序列化，再开始覆盖文件。
    text = json.dumps(
        documents,
        ensure_ascii=False,
        indent=2,
    )

    return storage.save_text(
        file_path,
        text + "\n",
    )