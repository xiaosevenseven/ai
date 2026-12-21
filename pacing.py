import asyncio


class StartGate:
    def __init__(
        self,
        interval: float,
    ):
        self.interval = interval

        self.lock = asyncio.Lock()

        self.next_start = 0.0

    async def wait(self) -> None:
        async with self.lock:
            loop = asyncio.get_running_loop()

            delay = (
                self.next_start
                - loop.time()
            )

            if delay > 0:
                await asyncio.sleep(delay)

            self.next_start = (
                loop.time()
                + self.interval
            )