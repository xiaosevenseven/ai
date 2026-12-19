import asyncio
from time import perf_counter

import httpx


async def main() -> None:
    async with httpx.AsyncClient(
        base_url="http://127.0.0.1:8765",
        timeout=2.0,
        trust_env=False,
    ) as client:
        async def fetch_slow() -> int:
            response = await client.get("/slow")

            response.raise_for_status()

            return response.status_code

        # 串行版本。
        start = perf_counter()

        sequential = []

        for _ in range(3):
            sequential.append(
                await fetch_slow()
            )

        print(
            "串行",
            sequential,
            round(perf_counter() - start, 2),
        )

        # 并发版本。
        start = perf_counter()

        concurrent = await asyncio.gather(
            fetch_slow(),
            fetch_slow(),
            fetch_slow(),
        )

        print(
            "并发",
            concurrent,
            round(perf_counter() - start, 2),
        )


if __name__ == "__main__":
    asyncio.run(main())