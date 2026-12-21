import asyncio

from collections.abc import (
    Awaitable,
    Callable,
)

import httpx

from contracts import (
    ContractError,
    FetchResult,
    parse_document,
)

from policies import (
    Settings,
    retry_delay,
)

from pacing import StartGate


RETRY_STATUSES = {
    429,
    502,
    503,
    504,
}

RETRY_ERRORS = (
    httpx.ConnectError,
    httpx.ConnectTimeout,
    httpx.ReadTimeout,
)


def validate_id(
    document_id: int,
) -> None:
    if (
        type(document_id) is not int
        or document_id <= 0
    ):
        raise ValueError(
            "文档 ID 必须是正整数"
        )


class ReliableDocumentApi:
    def __init__(
        self,
        client: httpx.AsyncClient,
        settings: Settings,
        *,
        sleep: Callable[
            [float],
            Awaitable[None],
        ] = asyncio.sleep,
    ):
        self.client = client

        self.settings = settings

        self.slots = asyncio.Semaphore(
            settings.concurrency
        )

        self.gate = StartGate(
            settings.min_interval
        )

        self.sleep = sleep

    async def fetch(
        self,
        document_id: int,
    ) -> FetchResult:
        validate_id(document_id)

        attempts = 0

        def failure(
            kind: str,
        ) -> FetchResult:
            return FetchResult(
                document_id=document_id,
                attempts=attempts,
                error=kind,
            )

        deadline = asyncio.timeout(
            self.settings.operation_timeout
        )

        try:
            async with deadline:
                for _ in range(
                    self.settings.max_attempts
                ):
                    try:
                        async with self.slots:
                            await self.gate.wait()

                            attempts += 1

                            response = (
                                await self.client.get(
                                    f"/documents/{document_id}"
                                )
                            )

                    except RETRY_ERRORS:
                        exhausted = (
                            attempts
                            >= self.settings.max_attempts
                        )

                        if exhausted:
                            raise

                        delay = retry_delay(
                            attempts,
                            self.settings,
                        )

                    else:
                        retryable = (
                            response.status_code
                            in RETRY_STATUSES
                        )

                        has_attempt_left = (
                            attempts
                            < self.settings.max_attempts
                        )

                        if (
                            retryable
                            and has_attempt_left
                        ):
                            delay = retry_delay(
                                attempts,
                                self.settings,
                                response.headers.get(
                                    "Retry-After"
                                ),
                            )

                        else:
                            document = parse_document(
                                response,
                                document_id,
                            )

                            return FetchResult(
                                document_id=document_id,
                                attempts=attempts,
                                document=document,
                            )

                    # 已经退出 Semaphore。
                    # 退避等待不占请求名额。
                    await self.sleep(delay)

        except TimeoutError:
            # 只把本上下文到期产生的超时
            # 归类为总预算耗尽。
            if not deadline.expired():
                raise

            return failure(
                "deadline"
            )

        except httpx.TimeoutException:
            return failure(
                "http_timeout"
            )

        except httpx.HTTPStatusError as exc:
            return failure(
                f"http_{exc.response.status_code}"
            )

        except httpx.RequestError:
            return failure(
                "network"
            )

        except ContractError as exc:
            return failure(
                f"contract_{exc.kind}"
            )

        raise AssertionError(
            "不可达：每次最终尝试都应返回或抛出异常"
        )

    async def fetch_many(
        self,
        document_ids: list[int],
    ) -> list[FetchResult]:
        if len(document_ids) > 20:
            raise ValueError(
                "教学版每批最多 20 个文档"
            )

        # 先验证全部输入，再创建任务。
        for document_id in document_ids:
            validate_id(document_id)

        async with asyncio.TaskGroup() as group:
            tasks = [
                group.create_task(
                    self.fetch(document_id)
                )
                for document_id in document_ids
            ]

        return [
            task.result()
            for task in tasks
        ]