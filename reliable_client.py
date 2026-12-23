import asyncio
from typing import Callable, Awaitable

import httpx

from contracts import FetchResult, parse_document, ContractError
from pacing import StartGate
from policies import Settings, retry_delay

RETRY_STATUSES = {429, 502, 503, 504}
RETRY_ERRORS = (
    httpx.ConnectError,
    httpx.ConnectTimeout,
    httpx.ReadTimeout,
)


"""
理解 HTTP 客户端的核心流程
"""


def validate_id(document_id: int) -> None:
    """验证文档 ID"""
    if type(document_id) is not int or document_id < 0:
        raise ValueError("文档 ID 必须是正整数")




class ReliableDocumentApi:
    def __init__(
            self,
            client: httpx.AsyncClient,
            settings: Settings,
            *,
            sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    ):
        self.client = client        # 保存异步客户端，后面通过它执行
        self.settings = settings    # 保存客户端运行参数
        self.slots = asyncio.Semaphore(settings.concurrency)    # 信号量可以限制同时执行某段代码的协程数量
        self.gate = StartGate(settings.min_interval)            # 控制请求开始的时间间隔
        self.sleep = sleep          # 把等待函数作为参数保存下来


    async def fetch(self, document_id: int) -> FetchResult:
        validate_id(document_id)    # 验证文档 ID
        attempts = 0                # 创建尝试次数变量

        def failure(kind: str) -> FetchResult:  #定义失败结果
            return FetchResult(
                document_id=document_id,
                attempts=attempts,
                error=kind,
            )

        deadline = asyncio.timeout(self.settings.operation_timeout) # 设置总时间预算
        try:
            async with deadline:
                for _ in range(self.settings.max_attempts):     # 控制尝试次数
                    try:
                        async with self.slots:                  # 等待信号量名额
                            await self.gate.wait()              # 等待允许开始请求的时间
                            attempts += 1                       # 增加实际请求次数
                            response = await self.client.get(   # 发送 HTTP GET 请求
                                f"/documents/{document_id}"
                            )
                    except RETRY_ERRORS:
                        if attempts >= self.settings.max_attempts:
                            raise
                        delay = retry_delay(attempts, self.settings)
                    else:   # 请求成功后
                        if (
                            response.status_code in RETRY_STATUSES  # 这些状态码对应的请求可能适合在一定的条件下再次尝试
                            and attempts < self.settings.max_attempts
                        ):
                            delay = retry_delay(
                                attempts,
                                self.settings,
                                response.headers.get("Retry-After"),
                            )
                        else:
                            document = parse_document(response, document_id)
                            return FetchResult(
                                document_id=document_id,
                                attempts=attempts,
                                document=document,
                            )

                    # 此时已经退出 Semaphore，退避不占请求名额。
                    await self.sleep(delay)
        except TimeoutError:
            if not deadline.expired():
                raise
            return failure("deadline")
        except httpx.TimeoutException:
            return failure("http_timeout")
        except httpx.HTTPStatusError as exc:
            return failure(f"http_{exc.response.status_code}")
        except httpx.RequestError:
            return failure("network")
        except ContractError as exc:
            return failure(f"contract_{exc.kind}")

        raise AssertionError("不可达：每次最终尝试都应返回或抛出异常")

    async def fetch_many(self, document_ids: list[int]) -> list[FetchResult]:
        if len(document_ids) > 20:
            raise ValueError("教学版每批最多 20 个文档")

        for document_id in document_ids:
            validate_id(document_id)

        async with asyncio.TaskGroup() as group:
            tasks = [
                group.create_task(self.fetch(document_id))
                for document_id in document_ids
            ]

        return [task.result() for task in tasks]
