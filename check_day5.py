from fastapi.testclient import TestClient

from day5_app import app


with TestClient(app) as client:
    original = app.state.http_client

    first = client.get(
        "/client-status"
    )

    second = client.get(
        "/client-status"
    )

    assert first.json() == {
        "closed": False,
    }

    assert second.json() == {
        "closed": False,
    }

    assert (
        app.state.http_client
        is original
    )

    assert not original.is_closed


assert original.is_closed

print("共享客户端已复用并正确关闭")