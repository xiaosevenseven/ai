import json
from pathlib import Path

import pytest

from ..document_manager import DocumentManager
from ..document_store import DataFormatError, DocumentStore


def test_round_trip_and_search(tmp_path):
    path = tmp_path / "data" / "documents.json"

    manager = DocumentManager(
        DocumentStore(path)
    )

    assert manager.documents == []

    first = manager.add(
        'Python "基础"',
        "Python,AI,python",
    )

    manager.add(
        "RAG 入门",
        "rag,ai",
    )

    restored = DocumentManager(
        DocumentStore(path)
    )

    assert restored.documents == manager.documents
    assert first["tags"] == ["python", "ai"]

    assert restored.search(
        " PYTHON "
    ) == [first]

    assert restored.search(" ") == []

    assert restored.statistics()[
        "tag_counts"
    ]["ai"] == 2

    assert restored.add(
        "第三篇",
        "",
    )["id"] == 3


def test_independent_instances(tmp_path):
    first = DocumentManager(
        DocumentStore(tmp_path / "a.json")
    )

    second = DocumentManager(
        DocumentStore(tmp_path / "b.json")
    )

    first.add("A", "")

    assert second.documents == []


def test_bad_files_are_preserved(tmp_path):
    path = tmp_path / "documents.json"

    bad_contents = [
        "",
        "   ",
        "[",
        "[] []",
        "null",
        "{}",
        "[{}]",
    ]

    for text in bad_contents:
        path.write_text(
            text,
            encoding="utf-8",
        )

        with pytest.raises(DataFormatError):
            DocumentStore(path).load()

        assert path.read_text(
            encoding="utf-8"
        ) == text


def test_duplicate_ids_are_rejected(tmp_path):
    path = tmp_path / "documents.json"

    data = [
        {
            "id": 1,
            "title": "A",
            "tags": [],
        },
        {
            "id": 1,
            "title": "B",
            "tags": [],
        },
    ]

    path.write_text(
        json.dumps(data),
        encoding="utf-8",
    )

    with pytest.raises(DataFormatError):
        DocumentStore(path).load()


def test_empty_title_does_not_save(tmp_path):
    path = tmp_path / "documents.json"

    manager = DocumentManager(
        DocumentStore(path)
    )

    with pytest.raises(
        ValueError,
        match="标题不能为空",
    ):
        manager.add("   ", "python")

    assert manager.documents == []
    assert not path.exists()


def test_save_failure_does_not_commit_memory(
    tmp_path,
    monkeypatch,
):
    path = tmp_path / "documents.json"
    store = DocumentStore(path)
    manager = DocumentManager(store)

    first = manager.add("A", "")
    before = path.read_text(encoding="utf-8")

    original_save = store.save

    def fail_save(documents):
        raise OSError("模拟保存失败")

    monkeypatch.setattr(
        store,
        "save",
        fail_save,
    )

    with pytest.raises(OSError):
        manager.add("B", "")

    assert manager.documents == [first]

    assert path.read_text(
        encoding="utf-8"
    ) == before

    monkeypatch.setattr(
        store,
        "save",
        original_save,
    )

    assert manager.add("B", "")["id"] == 2


def test_serialization_failure_preserves_file(
    tmp_path,
):
    path = tmp_path / "documents.json"
    store = DocumentStore(path)

    store.save([])

    before = path.read_text(encoding="utf-8")

    data = [
        {
            "id": 1,
            "title": "A",
            "tags": [],
            "extra": {"x"},
        }
    ]

    with pytest.raises(TypeError):
        store.save(data)

    assert path.read_text(
        encoding="utf-8"
    ) == before


def test_write_and_replace_failure_preserve_file(
    tmp_path,
    monkeypatch,
):
    path = tmp_path / "documents.json"
    store = DocumentStore(path)

    store.save([])

    before = path.read_text(encoding="utf-8")

    data = [
        {
            "id": 1,
            "title": "A",
            "tags": [],
        }
    ]

    original_write = Path.write_text
    original_replace = Path.replace

    def fail_write(self, *args, **kwargs):
        raise OSError("模拟临时文件写入失败")

    def fail_replace(self, target):
        raise OSError("模拟替换失败")

    monkeypatch.setattr(
        Path,
        "write_text",
        fail_write,
    )

    with pytest.raises(OSError):
        store.save(data)

    assert path.read_text(
        encoding="utf-8"
    ) == before

    monkeypatch.setattr(
        Path,
        "write_text",
        original_write,
    )

    monkeypatch.setattr(
        Path,
        "replace",
        fail_replace,
    )

    with pytest.raises(OSError):
        store.save(data)

    assert path.read_text(
        encoding="utf-8"
    ) == before

    monkeypatch.setattr(
        Path,
        "replace",
        original_replace,
    )

    # 正常清理后，目录中只剩正式数据文件。
    assert len(list(tmp_path.iterdir())) == 1


def test_success_event_is_logged(
    tmp_path,
    caplog,
):
    caplog.set_level("INFO")

    manager = DocumentManager(
        DocumentStore(tmp_path / "data.json")
    )

    manager.add("A", "")

    assert "document_added id=1" in caplog.text


def test_cleanup_failure_does_not_undo_commit(
    tmp_path,
    monkeypatch,
):
    import os

    manager = DocumentManager(
        DocumentStore(tmp_path / "documents.json")
    )

    def deny_rmdir(*args, **kwargs):
        raise PermissionError(
            "模拟临时目录清理失败"
        )

    monkeypatch.setattr(
        os,
        "rmdir",
        deny_rmdir,
    )

    result = manager.add("A", "")

    assert result["id"] == 1
    assert manager.store.load() == manager.documents