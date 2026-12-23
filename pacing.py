import asyncio


class StartGate:
    def __init__(self, interval: float):
        self.interval = interval        # 请求开始之间的最小时间间隔
        self.lock = asyncio.Lock()      # 用于协调多个协程访问时间记录
        self.next_start = 0.0           # 记录下次允许开始的时间

    async def wait(self) -> None:
        async with self.lock:                       # 尝试获取锁：如果锁空闲，当前协程进入下面缩进区域，如果锁已被其他协程持有，当前协程就等待
            loop = asyncio.get_running_loop()       # 获取当前正在运行的事件循环
            delay = self.next_start - loop.time()   # 计算还要等多久：剩余等待时间 = 下一次允许开始的时间 - 当前时间
            if delay > 0:   # 判断是否需要等待
                await asyncio.sleep(delay)  # 异步等待
            self.next_start = loop.time() + self.interval   # 更新时间：设置下一次允许开始的时间


