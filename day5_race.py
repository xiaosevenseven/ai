import asyncio


async def main():
    # 只模拟执行顺序，
    # 不把它当成完整数据库或 Redis 实现。
    database = {
        "title": "旧标题",
    }

    cache = {}

    old_read_done = asyncio.Event()
    writer_done = asyncio.Event()

    async def reader():
        # 此时缓存为空，读者从数据库读到旧值。
        old_value = database["title"]

        old_read_done.set()

        # 故意等写者提交并删除缓存后，再回填。
        await writer_done.wait()

        cache["title"] = old_value

    async def writer():
        await old_read_done.wait()

        database["title"] = "新标题"

        cache.pop("title", None)

        writer_done.set()

    await asyncio.gather(
        reader(),
        writer(),
    )

    print("数据库：", database["title"])
    print("缓存：", cache["title"])

    assert database["title"] == "新标题"
    assert cache["title"] == "旧标题"


if __name__ == "__main__":
    asyncio.run(main())