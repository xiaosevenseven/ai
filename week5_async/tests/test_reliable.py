import asyncio
from collections import defaultdict

import httpx
import pytest

from policies import Settings
from reliable_client import ReliableDocumentApi


def settings(**changes):
    return Settings(
        **{
            "min_interval": 0.0,
            "backoff_base": 0.0,
            **changes,
        }
    )


def client_for(handler):
    return httpx.AsyncClient(
        base_url="https://unit.test",
        transport=httpx.MockTransport(handler),
    )


def good(document_id=1):
    return {
        "id": document_id,
        "title": "测试文档",
        "tags": [],
    }


@pytest.mark.parametrize(
    "mode,error,expected_attempts",
    [
        ("recover", None, 3),
        ("missing", "http_404", 1),
        ("schema", "contract_schema", 1),
        ("json", "contract_json", 1),
        ("wrong_id", "contract_business", 1),
        ("read_timeout", "http_timeout", 3),
        ("quota", "http_429", 3),
    ],
)
def test_retry_rules(
    mode,
    error,
    expected_attempts,
):
    async def scenario():
        calls = []
        waits = []

        def handler(request):
            calls.append(request)

            if (
                mode == "recover"
                and len(calls) < 3
            ):
                return httpx.Response(503)

            if mode == "missing":
                return httpx.Response(
                    404,
                    content=b"not-json",
                )

            if mode == "schema":
                return httpx.Response(
                    200,
                    json={
                        **good(),
                        "id": "1",
                    },
                )

            if mode == "json":
                return httpx.Response(
                    200,
                    content=b"not-json",
                )

            if mode == "wrong_id":
                return httpx.Response(
                    200,
                    json=good(2),
                )

            if mode == "read_timeout":
                raise httpx.ReadTimeout(
                    "模拟",
                    request=request,
                )

            if mode == "quota":
                return httpx.Response(
                    429,
                    headers={
                        "Retry-After": "7",
                    },
                )

            return httpx.Response(
                200,
                json=good(),
            )

        async def record_wait(delay):
            waits.append(delay)

        async with client_for(handler) as client:
            result = await ReliableDocumentApi(
                client,
                settings(),
                sleep=record_wait,
            ).fetch(1)

        assert result.error == error

        assert (
            result.attempts
            == len(calls)
            == expected_attempts
        )

        assert (
            len(waits)
            == expected_attempts - 1
        )

        if mode == "quota":
            assert waits == [7.0, 7.0]

        if error is None:
            assert result.document.id == 1

    asyncio.run(scenario())


def test_retry_after_respects_total_budget():
    async def scenario():
        calls = []

        def handler(request):
            calls.append(request)

            return httpx.Response(
                429,
                headers={
                    "Retry-After": "5",
                },
            )

        async with client_for(handler) as client:
            result = await ReliableDocumentApi(
                client,
                settings(
                    operation_timeout=0.02,
                ),
            ).fetch(1)

        assert result.error == "deadline"

        assert (
            result.attempts
            == len(calls)
            == 1
        )

    asyncio.run(scenario())


def test_queue_wait_is_inside_budget():
    async def scenario():
        def handler(request):
            pytest.fail(
                "排队超时不应该发送请求"
            )

        async with client_for(handler) as client:
            api = ReliableDocumentApi(
                client,
                settings(
                    concurrency=1,
                    operation_timeout=0.02,
                ),
            )

            # 人为占用唯一名额。
            async with api.slots:
                result = await api.fetch(1)

        assert result.error == "deadline"

        assert result.attempts == 0

    asyncio.run(scenario())


def test_cancellation_releases_slot():
    async def scenario():
        started = asyncio.Event()
        cleaned = asyncio.Event()

        calls = 0

        async def handler(request):
            nonlocal calls

            calls += 1

            if calls == 1:
                started.set()

                try:
                    await asyncio.Event().wait()

                finally:
                    cleaned.set()

            return httpx.Response(
                200,
                json=good(),
            )

        async with client_for(handler) as client:
            api = ReliableDocumentApi(
                client,
                settings(concurrency=1),
            )

            task = asyncio.create_task(
                api.fetch(1)
            )

            await started.wait()

            task.cancel()

            with pytest.raises(
                asyncio.CancelledError
            ):
                await task

            assert cleaned.is_set()

            # 如果名额没有释放，这次调用会卡住。
            result = await asyncio.wait_for(
                api.fetch(1),
                timeout=0.5,
            )

            assert result.error is None

    asyncio.run(scenario())


def test_backoff_does_not_hold_slot():
    async def scenario():
        sleeping = asyncio.Event()
        resume = asyncio.Event()

        calls = defaultdict(int)

        def handler(request):
            document_id = int(
                request.url.path.rsplit(
                    "/",
                    1,
                )[1]
            )

            calls[document_id] += 1

            if (
                document_id == 1
                and calls[1] == 1
            ):
                return httpx.Response(503)

            return httpx.Response(
                200,
                json=good(document_id),
            )

        async def controlled_wait(delay):
            sleeping.set()

            await resume.wait()

        async with client_for(handler) as client:
            api = ReliableDocumentApi(
                client,
                settings(concurrency=1),
                sleep=controlled_wait,
            )

            first = asyncio.create_task(
                api.fetch(1)
            )

            try:
                await sleeping.wait()

                second = await asyncio.wait_for(
                    api.fetch(2),
                    timeout=0.5,
                )

                assert second.error is None

            finally:
                resume.set()

                first_result = await first

            assert first_result.attempts == 2

    asyncio.run(scenario())


def test_concurrency_limit():
    async def scenario():
        active = 0
        peak = 0

        async def handler(request):
            nonlocal active, peak

            active += 1
            peak = max(peak, active)

            try:
                await asyncio.sleep(0.01)

                document_id = int(
                    request.url.path.rsplit(
                        "/",
                        1,
                    )[1]
                )

                return httpx.Response(
                    200,
                    json=good(document_id),
                )

            finally:
                active -= 1

        async with client_for(handler) as client:
            results = await ReliableDocumentApi(
                client,
                settings(concurrency=2),
            ).fetch_many(
                [1, 2, 3, 4, 5, 6]
            )

        assert all(
            result.error is None
            for result in results
        )

        assert peak == 2

        assert active == 0

    asyncio.run(scenario())


def test_batch_limit_rejects_before_sending():
    async def scenario():
        def handler(request):
            pytest.fail(
                "超大批次不应该发送请求"
            )

        async with client_for(handler) as client:
            api = ReliableDocumentApi(
                client,
                settings(),
            )

            with pytest.raises(ValueError):
                await api.fetch_many(
                    list(range(1, 22))
                )

    asyncio.run(scenario())


def test_unexpected_timeout_is_not_a_deadline():
    async def scenario():
        def handler(request):
            return httpx.Response(503)

        async def broken_dependency(delay):
            raise TimeoutError(
                "依赖自身错误"
            )

        async with client_for(handler) as client:
            api = ReliableDocumentApi(
                client,
                settings(),
                sleep=broken_dependency,
            )

            with pytest.raises(
                TimeoutError,
                match="依赖自身错误",
            ):
                await api.fetch(1)

    asyncio.run(scenario())