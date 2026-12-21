import asyncio


async def main():
    # 管理有限的进入名额
    slots = asyncio.Semaphore(2)

    active = 0
    peak = 0

    async def job(index):
        nonlocal active, peak

        async with slots:
            active += 1
            peak = max(peak, active)

            try:
                print(
                    "开始",
                    index,
                    "当前执行数",
                    active,
                )

                await asyncio.sleep(0.05)

            finally:
                active -= 1

    await asyncio.gather(
        *(job(i) for i in range(6))
    )

    print("并发峰值：", peak)

    assert peak == 2


asyncio.run(main())