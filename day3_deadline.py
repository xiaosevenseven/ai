import asyncio


async def main():
    try:
        async with asyncio.timeout(0.05):
            for index in range(3):
                await asyncio.sleep(0.03)

                print(
                    "步骤完成",
                    index + 1,
                )

    except TimeoutError:
        print("整项操作超时")

    started = asyncio.Event()

    async def worker():
        try:
            started.set()

            await asyncio.sleep(10)

        finally:
            print("worker 清理资源")

    task = asyncio.create_task(worker())

    # 确认 worker 已经开始，再请求取消。
    await started.wait()

    task.cancel()

    try:
        await task

    except asyncio.CancelledError:
        print("调用者确认：任务已取消")


asyncio.run(main())