import json
import logging

import pytest
from pydantic import BaseModel, ValidationError

from ..log_config import JsonFormatter
from ..models import (
    Document,
    DocumentBatch,
    DocumentCreate,
    SearchRequest,
)
from ..service import DocumentManager
from ..store import DataFormatError, DocumentStore


def test_normalization_does_not_mutate_input():
    raw = {
        "title": "  Python 入门  ",
        "tags": [" Python ", "AI", "python", ""],
    }

    result = DocumentCreate.model_validate(raw)

    assert result.title == "Python 入门"
    assert result.tags == ["python", "ai"]
    assert raw["tags"][0] == " Python "


def test_constraints_and_strict_id():
    for bad in ["3", True, 3.5, 0]:
        with pytest.raises(ValidationError):
            Document(id=bad, title="A")

    assert Document(id=3, title="A").id == 3

    bad_inputs = [
        {"title": "  "},
        {"title": "A", "unknown": 1},
        {"title": "A", "tags": [1]},
    ]

    for data in bad_inputs:
        with pytest.raises(ValidationError):
            DocumentCreate.model_validate(data)


def test_nullable_and_default_are_different():
    class RequiredNullable(BaseModel):
        note: str | None

    class OptionalNullable(BaseModel):
        note: str | None = None

    with pytest.raises(ValidationError):
        RequiredNullable()

    assert RequiredNullable(note=None).note is None
    assert OptionalNullable().note is None


def test_collection_and_defaults():
    first = DocumentCreate(title="A")
    second = DocumentCreate(title="B")

    first.tags.append("x")

    assert second.tags == []

    with pytest.raises(ValidationError):
        DocumentBatch(documents=[
            Document(id=1, title="A"),
            Document(id=1, title="B"),
        ])


def test_old_list_format_round_trip(tmp_path):
    path = tmp_path / "documents.json"

    raw = [
        {
            "id": 1,
            "title": "Python 入门",
            "tags": ["python"],
        }
    ]

    path.write_text(
        json.dumps(raw, ensure_ascii=False),
        encoding="utf-8",
    )

    store = DocumentStore(path)
    manager = DocumentManager(store)

    second = manager.add(
        DocumentCreate(
            title="RAG",
            tags=["AI"],
        ),
        "op-add",
    )

    assert second.id == 2

    restored = DocumentManager(
        DocumentStore(path)
    )

    assert restored.statistics().total == 2

    assert isinstance(
        json.loads(
            path.read_text(encoding="utf-8")
        ),
        list,
    )


def test_bad_files_are_preserved(tmp_path):
    path = tmp_path / "documents.json"

    for text in ["", "[", "null", "{}", "[{}]"]:
        path.write_text(
            text,
            encoding="utf-8",
        )

        with pytest.raises(DataFormatError):
            DocumentStore(path).load()

        assert path.read_text(
            encoding="utf-8"
        ) == text


def test_returned_models_are_independent(tmp_path):
    manager = DocumentManager(
        DocumentStore(tmp_path / "data.json")
    )

    result = manager.add(
        DocumentCreate(title="Python"),
        "op-1",
    )

    result.tags.append("external")

    listed = manager.list_documents()
    listed[0].title = "Changed"

    found = manager.search(
        SearchRequest(keyword="python")
    )

    assert found[0].title == "Python"
    assert found[0].tags == []


def test_save_failure_does_not_change_memory(
    tmp_path,
    monkeypatch,
):
    path = tmp_path / "data.json"
    store = DocumentStore(path)
    manager = DocumentManager(store)

    manager.add(
        DocumentCreate(title="A"),
        "op-1",
    )

    before = path.read_text(encoding="utf-8")

    def fail(documents, operation_id):
        raise OSError("simulated")

    monkeypatch.setattr(store, "save", fail)

    with pytest.raises(OSError):
        manager.add(
            DocumentCreate(title="B"),
            "op-2",
        )

    assert manager.statistics().total == 1

    assert path.read_text(
        encoding="utf-8"
    ) == before


def test_mutation_and_copy_updates_require_revalidation(
    tmp_path,
):
    store = DocumentStore(
        tmp_path / "data.json"
    )

    document = Document(id=1, title="A")

    with pytest.raises(ValidationError):
        document.id = "bad"

    document.tags.append(123)

    with pytest.raises(ValidationError):
        store.save([document], "op-bad")

    bad_copy = Document(
        id=1,
        title="A",
    ).model_copy(
        update={"id": "bad"}
    )

    assert bad_copy.id == "bad"

    with pytest.raises(ValidationError):
        store.save([bad_copy], "op-bad")


def test_operation_id_is_shared(tmp_path, caplog):
    caplog.set_level("INFO")

    manager = DocumentManager(
        DocumentStore(tmp_path / "data.json")
    )

    manager.add(
        DocumentCreate(title="A"),
        "op-shared",
    )

    records = [
        record
        for record in caplog.records
        if record.getMessage() in {
            "documents_saved",
            "document_added",
        }
    ]

    assert len(records) == 2

    assert all(
        record.operation_id == "op-shared"
        for record in records
    )


def test_formatted_logs_exclude_raw_inputs(caplog):
    caplog.set_level("WARNING")

    logger = logging.getLogger("privacy_test")
    secret = "DO_NOT_LOG_THIS_SECRET"

    try:
        Document(
            id=secret,
            title="A",
        )
    except ValidationError:
        logger.exception(
            "validation_failed",
            extra={
                "operation_id": "op-safe",
                "raw_input": secret,
            },
        )

    text = JsonFormatter().format(
        caplog.records[-1]
    )

    row = json.loads(text)

    assert row["operation_id"] == "op-safe"
    assert row["error_type"] == "ValidationError"
    assert secret not in text
    assert "raw_input" not in row


def test_limits_and_output_schema():
    with pytest.raises(ValidationError):
        SearchRequest(
            keyword="A",
            limit=0,
        )

    schema = Document.model_json_schema()

    assert (
        schema["properties"]["id"]["type"]
        == "integer"
    )


def test_replace_failure_preserves_existing_file(
    tmp_path,
    monkeypatch,
):
    from pathlib import Path

    store = DocumentStore(
        tmp_path / "data.json"
    )

    store.save(
        [Document(id=1, title="A")],
        "op-1",
    )

    before = store.path.read_text(
        encoding="utf-8"
    )

    def fail_replace(self, target):
        raise OSError(
            "simulated replacement failure"
        )

    monkeypatch.setattr(
        Path,
        "replace",
        fail_replace,
    )

    with pytest.raises(OSError):
        store.save(
            [Document(id=2, title="B")],
            "op-2",
        )

    assert store.path.read_text(
        encoding="utf-8"
    ) == before