from contextlib import asynccontextmanager

import httpx

from fastapi import (
    FastAPI,
    Request,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 负责关闭 HTTP 客户端
    async with httpx.AsyncClient(
        trust_env=False,
    ) as client:
        # 把共享对象放在 app.state.http_client
        app.state.http_client = client

        print("启动：创建 HTTP 客户端")

        try:
            yield

        finally:
            del app.state.http_client

    print(
        "关闭：客户端已关闭",
        client.is_closed,
    )


app = FastAPI(
    lifespan=lifespan,
)


@app.get("/client-status")
async def client_status(request: Request):
    # 路由再通过 request.app.state.http_client
    return {
        "closed": (
            request.app.state
            .http_client.is_closed
        ),
    }