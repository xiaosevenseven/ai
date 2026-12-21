import asyncio

from pacing import StartGate


async def main():
    gate = StartGate(0.1)

    loop = asyncio.get_running_loop()

    start = loop.time()

    async def job(index):
        await gate.wait()

        print(
            index,
            round(
                loop.time() - start,
                3,
            ),
        )

    await asyncio.gather(
        *(job(i) for i in range(4))
    )


asyncio.run(main())