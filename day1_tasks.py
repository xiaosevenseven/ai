import asyncio


async def slow():
    try:
        await asyncio.sleep(0.15)
        print("慢任务完成")
        return "slow-result"
    finally:
        print("慢任务清理资源")


async def fail():
    await asyncio.sleep(0.03)
    raise ValueError("模拟失败")


async def main():
    print("实验一：gather")

    task = asyncio.create_task(slow())

    try:
        # 异步编程：同时执行里面的函数（默认遇到错误时，不会自动取消所有其他任务）
        await asyncio.gather(
            task,
            fail(),
        )
    except ValueError:
        print(
            "捕获错误，慢任务是否结束：",
            task.done(),
        )

    # gather 抛错后，慢任务仍可能运行。
    # 我们仍然负责等待它。
    print(
        "仍然负责等待慢任务：",
        await task,
    )

    print("实验二：TaskGroup")

    try:
        # TaskGroup 管理一组任务的共同生命周期
        # 当一个子任务抛出非取消异常时，TaskGroup 会取消其余未完成任务，并等待它们完成清理
        async with asyncio.TaskGroup() as group:
            group.create_task(slow())
            group.create_task(fail())

    except* ValueError as errors:
        print(
            "捕获异常组，错误数量：",
            len(errors.exceptions),
        )


asyncio.run(main())