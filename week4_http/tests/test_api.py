import asyncio
import threading
from http.server import ThreadingHTTPServer

import httpx
import pytest

from api_client import (
    AsyncDocumentApi,
    DocumentApi,
)
from demo_server import Handler
from response_parser import ResponseContractError


GOOD = {
    "id": 1,
    "title": "Python 入门",
    "tags": ["python"],
}


def test_success_and_request():
    def handler(request):
        assert request.method == "GET"
        assert request.url.path == "/documents/1"

        return httpx.Response(
            200,
            json=GOOD,
        )

    with httpx.Client(
        base_url="https://unit.test",
        transport=httpx.MockTransport(handler),
    ) as client:
        document = DocumentApi(
            client
        ).get_document(1)

        assert document.id == 1
        assert document.title == "Python 入门"


@pytest.mark.parametrize(
    "status",
    [404, 429, 503],
)
def test_http_error_is_not_a_schema_error(
    status,
):
    def handler(request):
        # 正文故意不是 JSON。
        # 应优先报告 HTTP 错误。
        return httpx.Response(
            status,
            content=b"not-json",
        )

    with httpx.Client(
        base_url="https://unit.test",
        transport=httpx.MockTransport(handler),
    ) as client:
        with pytest.raises(
            httpx.HTTPStatusError
        ) as caught:
            DocumentApi(
                client
            ).get_document(1)

    assert (
        caught.value.response.status_code
        == status
    )


@pytest.mark.parametrize(
    "body,kind",
    [
        (
            b'{"id":',
            "json",
        ),
        (
            b'{"id":"1","title":"Python","tags":[]}',
            "schema",
        ),
        (
            b'{"id":1,"title":"Python"}',
            "schema",
        ),
        (
            b'{"id":2,"title":"Python","tags":[]}',
            "business",
        ),
    ],
)
def test_invalid_response(
    body,
    kind,
):
    def handler(request):
        return httpx.Response(
            200,
            content=body,
        )

    with httpx.Client(
        base_url="https://unit.test",
        transport=httpx.MockTransport(handler),
    ) as client:
        with pytest.raises(
            ResponseContractError
        ) as caught:
            DocumentApi(
                client
            ).get_document(1)

    assert caught.value.kind == kind


@pytest.mark.parametrize(
    "bad_id",
    [0, -1, "1", True],
)
def test_invalid_id_does_not_send_request(
    bad_id,
):
    def handler(request):
        pytest.fail(
            "非法 ID 不应该触发网络请求"
        )

    with httpx.Client(
        base_url="https://unit.test",
        transport=httpx.MockTransport(handler),
    ) as client:
        with pytest.raises(ValueError):
            DocumentApi(
                client
            ).get_document(bad_id)


def test_async_api():
    def handler(request):
        document_id = int(
            request.url.path.rsplit("/", 1)[1]
        )

        return httpx.Response(
            200,
            json={
                **GOOD,
                "id": document_id,
            },
        )

    async def scenario():
        async with httpx.AsyncClient(
            base_url="https://unit.test",
            transport=httpx.MockTransport(handler),
        ) as client:
            api = AsyncDocumentApi(client)

            documents = await asyncio.gather(
                api.get_document(1),
                api.get_document(2),
            )

            assert [
                doc.id
                for doc in documents
            ] == [1, 2]

    asyncio.run(scenario())


@pytest.fixture
def local_url():
    # 端口 0：由操作系统分配空闲端口。
    server = ThreadingHTTPServer(
        ("127.0.0.1", 0),
        Handler,
    )

    thread = threading.Thread(
        target=server.serve_forever,
        daemon=True,
    )

    thread.start()

    try:
        yield (
            "http://127.0.0.1:"
            f"{server.server_port}"
        )
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


def test_real_http_get_and_post(
    local_url,
):
    with httpx.Client(
        base_url=local_url,
        timeout=2.0,
        trust_env=False,
    ) as client:
        document = DocumentApi(
            client
        ).get_document(1)

        assert document.title == "Python 入门"

        response = client.post(
            "/echo",
            json={"title": "练习"},
        )

        response.raise_for_status()

        assert response.json() == {
            "received": {
                "title": "练习",
            }
        }


def test_real_read_timeout(
    local_url,
):
    timeout = httpx.Timeout(
        2.0,
        read=0.05,
    )

    with httpx.Client(
        base_url=local_url,
        timeout=timeout,
        trust_env=False,
    ) as client:
        with pytest.raises(
            httpx.ReadTimeout
        ):
            client.get("/slow")