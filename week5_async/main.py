import asyncio

from uuid import uuid4

import httpx

from policies import Settings
from reliable_client import ReliableDocumentApi


async def main() -> None:
    settings = Settings()

    async with httpx.AsyncClient(
        base_url="http://127.0.0.1:8766",

        timeout=httpx.Timeout(
            1.0,
            read=0.1,
        ),

        limits=httpx.Limits(
            max_connections=(
                settings.concurrency
            ),
            max_keepalive_connections=(
                settings.concurrency
            ),
        ),

        headers={
            "X-Demo-Run": uuid4().hex,
        },

        follow_redirects=False,

        trust_env=False,
    ) as client:
        api = ReliableDocumentApi(
            client,
            settings,
        )

        results = await api.fetch_many(
            [1, 2, 3, 4, 5, 6, 999]
        )

    for result in results:
        if result.document is not None:
            value = result.document.title
        else:
            value = result.error

        print(
            result.document_id,
            result.attempts,
            value,
        )

    print(
        "成功数量：",
        sum(
            result.error is None
            for result in results
        ),
    )


if __name__ == "__main__":
    asyncio.run(main())