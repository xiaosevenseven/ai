import asyncio
import os
import sqlite3
from contextlib import closing
from io import StringIO
from types import SimpleNamespace
from unittest.mock import Mock, call

import httpx
import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from kombu.exceptions import OperationalError

from document_api.app import create_app
from document_api.config import AppConfig
from document_api.job_runner import run_job
from document_api.request_logs import make_logger


BASE = "/api/v1/summary-jobs"

BODY = {
    "text": "  先理解，\n再练习。  ",
    "max_chars": 20,
}


@pytest.fixture
def jobs(tmp_path, monkeypatch):
    for name in list(os.environ):
        if name.upper().startswith("DOCAPI_"):
            monkeypatch.delenv(name)

    path = tmp_path / "jobs.db"

    migration = Config("alembic.ini")
    migration.attributes["database_path"] = path

    command.upgrade(migration, "head")

    def block_upstream(request):
        raise AssertionError(
            "本地任务测试不应请求上游："
            f"{request.url}"
        )

    app = create_app(
        config=AppConfig(
            database_path=path,
            _env_file=None,
        ),
        transport=httpx.MockTransport(
            block_upstream
        ),
        logger=make_logger(StringIO()),
    )

    with TestClient(app) as client:
        send = Mock()

        monkeypatch.setattr(
            app.app.state.task_queue,
            "send_task",
            send,
        )

        yield SimpleNamespace(
            client=client,
            path=path,
            send=send,
        )


def submit(
    jobs,
    key="lesson-key",
    **changes,
):
    return jobs.client.post(
        BASE,
        headers={
            "Idempotency-Key": key,
        },
        json=BODY | changes,
    )


def saved_rows(path):
    with closing(
        sqlite3.connect(path)
    ) as connection:
        connection.row_factory = sqlite3.Row

        return [
            dict(row)
            for row in connection.execute(
                "SELECT * FROM summary_jobs"
            )
        ]


def published(job_id):
    return call(
        "summary.run",
        args=[job_id],
        task_id=job_id,
        retry=False,
    )


def test_submission_requires_key_and_pending_means_saved(
    jobs,
):
    assert jobs.client.post(
        BASE,
        json=BODY,
    ).status_code == 422

    assert saved_rows(jobs.path) == []
    jobs.send.assert_not_called()

    response = submit(jobs)

    assert response.status_code == 202

    job = response.json()["job"]

    assert job == {
        "id": job["id"],
        "status": "pending",
        "result": None,
        "error_code": None,
    }

    assert response.json()["dispatch"] == "sent"

    assert response.headers["location"] == (
        f"{BASE}/{job['id']}"
    )

    fetched = jobs.client.get(
        response.headers["location"]
    )

    assert fetched.status_code == 200
    assert fetched.json() == job

    assert saved_rows(jobs.path) == [{
        **job,
        "request_key": "lesson-key",
        "input_text": BODY["text"],
        "max_chars": 20,
    }]

    assert jobs.send.call_args_list == [
        published(job["id"])
    ]


def test_request_key_reuses_one_row_but_may_publish_again(
    jobs,
):
    first = submit(jobs)
    repeated = submit(jobs)

    assert first.status_code == 202
    assert repeated.status_code == 202

    assert first.json() == repeated.json()

    job_id = first.json()["job"]["id"]

    assert len(saved_rows(jobs.path)) == 1

    assert jobs.send.call_args_list == [
        published(job_id),
        published(job_id),
    ]

    for changes in (
        {"text": "不同输入"},
        {"max_chars": 21},
    ):
        conflict = submit(
            jobs,
            **changes,
        )

        assert conflict.status_code == 409

        assert (
            conflict.json()["detail"]["code"]
            == "idempotency_conflict"
        )

    assert len(saved_rows(jobs.path)) == 1
    assert jobs.send.call_count == 2


def test_failed_publish_keeps_pending_job_for_redispatch(
    jobs,
):
    jobs.send.side_effect = OperationalError(
        "broker unavailable"
    )

    response = submit(jobs)

    assert response.status_code == 202

    job = response.json()["job"]

    assert (
        response.json()["dispatch"]
        == "unconfirmed"
    )

    assert job["status"] == "pending"

    assert (
        saved_rows(jobs.path)[0]["id"]
        == job["id"]
    )

    assert jobs.client.get(
        response.headers["location"]
    ).json() == job

    jobs.send.side_effect = None

    retried = jobs.client.post(
        f"{BASE}/{job['id']}/dispatch"
    )

    assert retried.status_code == 202

    assert retried.json() == {
        "job": job,
        "dispatch": "sent",
    }

    assert jobs.send.call_args_list == [
        published(job["id"]),
        published(job["id"]),
    ]

    assert len(saved_rows(jobs.path)) == 1


def test_duplicate_execution_applies_result_once(
    jobs,
):
    job_id = submit(jobs).json()["job"]["id"]

    async def duplicate_delivery():
        return await asyncio.gather(
            run_job(jobs.path, job_id),
            run_job(jobs.path, job_id),
        )

    outcomes = asyncio.run(
        duplicate_delivery()
    )

    assert sorted(outcomes) == [
        "applied",
        "ignored",
    ]

    result = jobs.client.get(
        f"{BASE}/{job_id}"
    ).json()

    assert result == {
        "id": job_id,
        "status": "succeeded",
        "result": "先理解， 再练习。",
        "error_code": None,
    }

    before = saved_rows(jobs.path)

    assert asyncio.run(
        run_job(jobs.path, job_id)
    ) == "ignored"

    assert saved_rows(jobs.path) == before

    assert jobs.client.get(
        f"{BASE}/{job_id}"
    ).json() == result


def test_blank_text_is_business_failure_and_needs_no_redispatch(
    jobs,
):
    response = submit(
        jobs,
        text=" \n\t ",
    )

    assert response.status_code == 202

    job_id = response.json()["job"]["id"]

    assert asyncio.run(
        run_job(jobs.path, job_id)
    ) == "applied"

    failed = {
        "id": job_id,
        "status": "failed",
        "result": None,
        "error_code": "empty_text",
    }

    assert jobs.client.get(
        f"{BASE}/{job_id}"
    ).json() == failed

    jobs.send.reset_mock()

    repeated = jobs.client.post(
        f"{BASE}/{job_id}/dispatch"
    )

    assert repeated.status_code == 202

    assert repeated.json() == {
        "job": failed,
        "dispatch": "not_needed",
    }

    assert asyncio.run(
        run_job(jobs.path, job_id)
    ) == "ignored"

    jobs.send.assert_not_called()


def test_missing_and_completed_jobs_do_not_publish(
    jobs,
):
    missing = f"{BASE}/{'0' * 32}"

    assert jobs.client.get(
        missing
    ).status_code == 404

    assert jobs.client.post(
        f"{missing}/dispatch"
    ).status_code == 404

    jobs.send.assert_not_called()

    job_id = submit(jobs).json()["job"]["id"]

    assert asyncio.run(
        run_job(jobs.path, job_id)
    ) == "applied"

    completed = jobs.client.get(
        f"{BASE}/{job_id}"
    ).json()

    jobs.send.reset_mock()

    for response in (
        submit(jobs),
        jobs.client.post(
            f"{BASE}/{job_id}/dispatch"
        ),
    ):
        assert response.status_code == 202

        assert response.json() == {
            "job": completed,
            "dispatch": "not_needed",
        }

    assert len(saved_rows(jobs.path)) == 1

    jobs.send.assert_not_called()