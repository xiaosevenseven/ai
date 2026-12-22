import io
import json
import os

import httpx
import pytest

from fastapi.testclient import TestClient
from pydantic import ValidationError

from document_api.app import create_app
from document_api.config import AppConfig
from document_api.request_logs import make_logger


@pytest.fixture(autouse=True)
def isolated_settings(
    monkeypatch,
    tmp_path,
):
    for key in list(os.environ):
        if key.upper().startswith(
            "DOCAPI_"
        ):
            monkeypatch.delenv(key)

    monkeypatch.chdir(tmp_path)


def config(**changes):
    return AppConfig(
        _env_file=None,
        **{
            "min_interval": 0.0,
            "max_attempts": 1,
            **changes,
        },
    )


def make_app(
    handler,
    stream,
    **changes,
):
    return create_app(
        config=config(**changes),
        transport=httpx.MockTransport(
            handler
        ),
        logger=make_logger(stream),
    )


def test_config_priority(
    monkeypatch,
    tmp_path,
):
    env_file = tmp_path / ".env"

    env_file.write_text(
        "DOCAPI_CONCURRENCY=3\n"
        "DOCAPI_DOCS_ENABLED=false\n",
        encoding="utf-8",
    )

    assert AppConfig(
        _env_file=env_file
    ).concurrency == 3

    assert AppConfig(
        _env_file=env_file
    ).docs_enabled is False

    monkeypatch.setenv(
        "DOCAPI_CONCURRENCY",
        "5",
    )

    assert AppConfig(
        _env_file=env_file
    ).concurrency == 5

    assert AppConfig(
        _env_file=env_file,
        concurrency=7,
    ).concurrency == 7

    assert AppConfig(
        _env_file=None
    ).concurrency == 5

    monkeypatch.delenv(
        "DOCAPI_CONCURRENCY"
    )

    assert AppConfig(
        _env_file=None
    ).concurrency == 2


@pytest.mark.parametrize(
    "value",
    [0, 21, "invalid"],
)
def test_bad_config_fails_early(value):
    with pytest.raises(ValidationError):
        config(concurrency=value)


@pytest.mark.parametrize(
    "path,status,expected_calls",
    [
        (
            "/api/v1/documents/1",
            200,
            1,
        ),
        (
            "/api/v1/documents/999",
            404,
            1,
        ),
        (
            "/api/v1/documents/0",
            422,
            0,
        ),
        (
            "/api/v1/documents/600",
            500,
            1,
        ),
        (
            "/unknown/RAW_PATH_MARKER",
            404,
            0,
        ),
    ],
)
def test_request_id_error_and_log(
    path,
    status,
    expected_calls,
):
    stream = io.StringIO()
    calls = []

    def handler(request):
        calls.append(request)

        number = int(
            request.url.path.rsplit(
                "/",
                1,
            )[1]
        )

        if number == 600:
            raise RuntimeError(
                "PRIVATE_EXCEPTION_MARKER"
            )

        if number == 999:
            return httpx.Response(404)

        return httpx.Response(
            200,
            json={
                "id": number,
                "title": "文档",
                "tags": [],
            },
        )

    app = make_app(
        handler,
        stream,
    )

    with TestClient(
        app,
        raise_server_exceptions=False,
    ) as client:
        response = client.get(
            path + "?token=QUERY_MARKER",
            headers={
                "X-Request-ID": "CLIENT_MARKER",
            },
        )

    assert response.status_code == status

    assert len(calls) == expected_calls

    request_id = response.headers[
        "x-request-id"
    ]

    assert len(request_id) == 32

    # 确认是十六进制形式。
    int(request_id, 16)

    record = json.loads(
        stream.getvalue()
    )

    assert record["request_id"] == request_id
    assert record["status"] == status
    assert record["body_finished"] is True

    expected_route = (
        "<unresolved>"
        if path.startswith("/unknown")
        else "/api/v1/documents/{document_id}"
    )

    assert record["route"] == expected_route

    assert record["error_type"] == (
        "RuntimeError"
        if status == 500
        else None
    )

    if status >= 400:
        assert (
            response.json()["request_id"]
            == request_id
        )

    for marker in (
        "QUERY_MARKER",
        "RAW_PATH_MARKER",
        "PRIVATE_EXCEPTION_MARKER",
        "CLIENT_MARKER",
    ):
        assert marker not in stream.getvalue()
        assert marker not in response.text


def test_invalid_body_is_not_logged_or_sent():
    stream = io.StringIO()

    def handler(request):
        pytest.fail(
            "无效请求不应访问上游"
        )

    app = make_app(
        handler,
        stream,
    )

    with TestClient(app) as client:
        for body in (
            {"document_ids": []},
            {"document_ids": [1, 1]},
            {"document_ids": ["BODY_MARKER"]},
        ):
            response = client.post(
                "/api/v1/documents/batch",
                json=body,
            )

            assert response.status_code == 422

            assert (
                response.json()["detail"]["code"]
                == "invalid_request"
            )

            assert response.json()["issues"]

            assert (
                "BODY_MARKER"
                not in response.text
            )

    records = [
        json.loads(line)
        for line
        in stream.getvalue().splitlines()
    ]

    assert len({
        record["request_id"]
        for record in records
    }) == 3

    assert "BODY_MARKER" not in stream.getvalue()


def test_batch_and_shared_lifespan():
    stream = io.StringIO()

    def handler(request):
        number = int(
            request.url.path.rsplit(
                "/",
                1,
            )[1]
        )

        if number == 999:
            return httpx.Response(404)

        return httpx.Response(
            200,
            json={
                "id": number,
                "title": "文档",
                "tags": [],
            },
        )

    app = make_app(
        handler,
        stream,
    )

    with TestClient(app) as client:
        shared = app.app.state.http_client

        api = app.app.state.document_api

        assert client.get(
            "/api/v1/documents/1"
        ).status_code == 200

        response = client.post(
            "/api/v1/documents/batch",
            json={
                "document_ids": [2, 999, 1],
            },
        )

        assert response.status_code == 200

        body = response.json()

        assert (
            body["success_count"],
            body["failure_count"],
        ) == (2, 1)

        assert [
            item["document_id"]
            for item in body["items"]
        ] == [2, 999, 1]

        assert (
            app.app.state.http_client
            is shared
        )

        assert (
            app.app.state.document_api
            is api
        )

    assert shared.is_closed

    assert not hasattr(
        app.app.state,
        "http_client",
    )


def test_docs_can_be_disabled():
    def handler(request):
        pytest.fail(
            "这些接口不应访问上游"
        )

    app = make_app(
        handler,
        io.StringIO(),
        docs_enabled=False,
    )

    with TestClient(app) as client:
        assert client.get(
            "/docs"
        ).status_code == 404

        assert client.get(
            "/openapi.json"
        ).status_code == 404

        assert client.get(
            "/health"
        ).status_code == 200