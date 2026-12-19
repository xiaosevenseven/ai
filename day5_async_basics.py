import asyncio
from time import perf_counter


async def task(
    name: str,
    delay: float,
) -> str:
    print("开始", name)

    await asyncio.sleep(delay)

    print("结束", name)
    return name


async def main() -> None:
    # 这里只创建协程对象。
    coroutine = task("观察协程", 0.1)

    print(
        "已创建协程，还没进入 task 函数体"
    )

    # 到这里才开始推进这个协程。
    await coroutine

    # 实验一：逐个等待。
    start = perf_counter()

    first = await task("串行 A", 0.2)
    second = await task("串行 B", 0.3)

    print(
        "串行结果",
        [first, second],
        round(perf_counter() - start, 2),
    )

    # 实验二：让两个协程并发推进。
    start = perf_counter()

    results = await asyncio.gather(
        task("并发 A", 0.2),
        task("并发 B", 0.3),
    )

    print(
        "并发结果",
        results,
        round(perf_counter() - start, 2),
    )


if __name__ == "__main__":
    asyncio.run(main())