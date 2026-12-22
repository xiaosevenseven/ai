from fastapi import FastAPI


app = FastAPI(
    title="第六周练习 API",
    version="0.1.0",
)


@app.get("/health")
async def health():
    return {
        "status": "ok",
    }


@app.get("/hello/{name}")
async def hello(name: str):
    return {
        "message": f"你好，{name}",
    }