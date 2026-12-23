import asyncio


async def background_work():
    try:
        await asyncio.sleep(10)
        print("处理完成")
    except asyncio.CancelledError:
        print("事件循环关闭，内存任务被取消")
        raise

async def main():
    task = asyncio.create_task(background_work())

    # 让后台协程获得一次执行机会
    await asyncio.sleep(0)

    print("主协程返回；任务尚未完成：", not task.done())     # 内存中的异步任务仍然依赖当前程序和事件循环的生命周期，当主协程关闭后，清理并关闭整个事件循环

if __name__ == "__main__":
    asyncio.run(main())