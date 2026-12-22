import io

from fastapi import FastAPI
from starlette.testclient import TestClient

from document_api.request_logs import RequestLogMiddleware, make_logger

api = FastAPI()

@api.get("/ping")
async def ping():
    return {"ping": "pong"}

buffer = io.StringIO()

app = RequestLogMiddleware(api, make_logger(buffer))


with TestClient(app) as client:
    response = client.get("/ping")

print(response.headers["x-request-id"])
print(buffer.getvalue())