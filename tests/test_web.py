import httpx
import pytest

from fastapi.testclient import TestClient

from contracts import (
    Document,
    FetchResult,
)

from policies import Settings

from web_api import (
    create_app,
    get_document_api,
)


def make_app(handler):
    return create_app(
        transport=httpx.MockTransport(
            handler
        ),
        settings=Settings(
            min_interval=0.0,
            backoff_base=0.0,
            max_attempts=1,
        ),
    )


def payload(document_id):
    return {
        "id": document_id,
        "title": f"文档 {document_id}",
        "tags": [],
    }


def no_upstream(request):
    pytest.fail(
        f"不应请求上游：{request.url}"
    )


def test_health_and_openapi():
    with TestClient(
        make_app(no_upstream)
    ) as client:
        assert client.get(
            "/health"
        ).json() == {
            "status": "ok",
        }

        response = client.get(
            "/openapi.json"
        )

    assert response.status_code == 200

    paths = response.json()["paths"]

    assert "get" in paths[
        "/api/v1/documents/{document_id}"
    ]

    assert "post" in paths[
        "/api/v1/documents/batch"
    ]

    documented_responses = paths[
        "/api/v1/documents/{document_id}"
    ]["get"]["responses"]

    assert {
        "404",
        "502",
        "503",
        "504",
    } <= set(documented_responses)


def test_get_document():
    calls = []

    def handler(request):
        calls.append(
            (
                request.method,
                request.url.path,
            )
        )

        return httpx.Response(
            200,
            json=payload(7),
        )

    with TestClient(
        make_app(handler)
    ) as client:
        response = client.get(
            "/api/v1/documents/7"
        )

    assert response.status_code == 200

    assert response.json() == payload(7)

    assert calls == [
        (
            "GET",
            "/documents/7",
        )
    ]


@pytest.mark.parametrize(
    "document_id",
    ["0", "abc"],
)
def test_invalid_path_never_calls_upstream(
    document_id,
):
    with TestClient(
        make_app(no_upstream)
    ) as client:
        response = client.get(
            "/api/v1/documents/"
            f"{document_id}"
        )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "body",
    [
        {},
        {
            "document_ids": [],
        },
        {
            "document_ids": [1, 1],
        },
        {
            "document_ids": ["1"],
        },
        {
            "document_ids": [1],
            "extra": True,
        },
        {
            "document_ids": list(
                range(1, 22)
            ),
        },
        {
            "document_ids": [0],
        },
    ],
)
def test_invalid_batch_never_calls_upstream(
    body,
):
    with TestClient(
        make_app(no_upstream)
    ) as client:
        response = client.post(
            "/api/v1/documents/batch",
            json=body,
        )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "upstream,status,code",
    [
        (
            404,
            404,
            "document_not_found",
        ),
        (
            "schema",
            502,
            "upstream_failure",
        ),
        (
            "timeout",
            504,
            "upstream_timeout",
        ),
        (
            429,
            503,
            "upstream_unavailable",
        ),
        (
            503,
            503,
            "upstream_unavailable",
        ),
    ],
)
def test_upstream_error_mapping(
    upstream,
    status,
    code,
):
    calls = []

    def handler(request):
        calls.append(request)

        if upstream == "timeout":
            raise httpx.ReadTimeout(
                "模拟超时",
                request=request,
            )

        if upstream == "schema":
            return httpx.Response(
                200,
                json={
                    "id": "1",
                },
            )

        return httpx.Response(upstream)

    with TestClient(
        make_app(handler)
    ) as client:
        response = client.get(
            "/api/v1/documents/1"
        )

    assert response.status_code == status

    detail = response.json()["detail"]

    assert detail["code"] == code

    assert (
        isinstance(detail["message"], str)
        and detail["message"]
    )

    assert len(calls) == 1


def test_batch_partial_failure_keeps_input_order():
    def handler(request):
        document_id = int(
            request.url.path.rsplit(
                "/",
                1,
            )[1]
        )

        if document_id == 2:
            return httpx.Response(404)

        return httpx.Response(
            200,
            json=payload(document_id),
        )

    with TestClient(
        make_app(handler)
    ) as client:
        response = client.post(
            "/api/v1/documents/batch",
            json={
                "document_ids": [3, 2, 1],
            },
        )

    assert response.status_code == 200

    body = response.json()

    assert (
        body["success_count"],
        body["failure_count"],
    ) == (2, 1)

    assert body["items"] == [
        {
            "document_id": 3,
            "attempts": 1,
            "document": payload(3),
            "error": None,
        },
        {
            "document_id": 2,
            "attempts": 1,
            "document": None,
            "error": "http_404",
        },
        {
            "document_id": 1,
            "attempts": 1,
            "document": payload(1),
            "error": None,
        },
    ]


def test_lifespan_reuses_and_closes_resources():
    observed = []

    def handler(request):
        observed.append(
            (
                app.state.http_client,
                app.state.document_api,
            )
        )

        return httpx.Response(
            200,
            json=payload(1),
        )

    app = make_app(handler)

    with TestClient(app) as client:
        http_client = app.state.http_client

        api = app.state.document_api

        assert api.client is http_client

        assert not http_client.is_closed

        for _ in range(2):
            response = client.get(
                "/api/v1/documents/1"
            )

            assert response.status_code == 200

        assert all(
            saved_client is http_client
            and saved_api is api
            for saved_client, saved_api
            in observed
        )

        assert len(observed) == 2

    assert http_client.is_closed

    assert not hasattr(
        app.state,
        "http_client",
    )

    assert not hasattr(
        app.state,
        "document_api",
    )


def test_dependency_override():
    class StubApi:
        async def fetch(
            self,
            document_id,
        ):
            return FetchResult(
                document_id=document_id,
                attempts=0,
                document=Document(
                    **payload(document_id)
                ),
            )

    app = make_app(no_upstream)

    app.dependency_overrides[
        get_document_api
    ] = lambda: StubApi()

    try:
        with TestClient(app) as client:
            response = client.get(
                "/api/v1/documents/9"
            )

        assert response.status_code == 200

        assert response.json() == payload(9)

    finally:
        app.dependency_overrides.clear()