import asyncio

import httpx

from api_client import AsyncDocumentApi
from response_parser import ResponseContractError


async def main() -> None:
    async with httpx.AsyncClient(
        base_url="http://127.0.0.1:8765",
        timeout=httpx.Timeout(
            2.0,
            connect=1.0,
        ),
        follow_redirects=False,
        trust_env=False,
    ) as client:
        api = AsyncDocumentApi(client)

        async def fetch_one(
            document_id: int,
        ) -> str:
            try:
                document = await api.get_document(
                    document_id
                )

            except httpx.TimeoutException:
                return f"{document_id}: 超时"

            except httpx.HTTPStatusError as exc:
                return (
                    f"{document_id}: "
                    f"HTTP {exc.response.status_code}"
                )

            except httpx.RequestError:
                return f"{document_id}: 网络失败"

            except ResponseContractError as exc:
                return (
                    f"{document_id}: "
                    f"数据错误 {exc.kind}"
                )

            return (
                f"{document.id}: "
                f"{document.title}"
            )

        results = await asyncio.gather(
            fetch_one(1),
            fetch_one(2),
            fetch_one(999),
        )

        for result in results:
            print(result)


if __name__ == "__main__":
    asyncio.run(main())