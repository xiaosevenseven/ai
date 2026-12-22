from fastapi.testclient import TestClient

from day4_app import (
    DocumentService,
    app,
    get_service,
)


class FakeService(DocumentService):
    async def title(
        self,
        document_id: int,
    ) -> str:
        return "测试返回"


app.dependency_overrides[
    get_service
] = lambda: FakeService()


try:
    with TestClient(app) as client:
        response = client.get(
            "/documents/3"
        )

        assert response.status_code == 200

        assert response.json() == {
            "id": 3,
            "title": "测试返回",
        }

        print(response.json())

finally:
    app.dependency_overrides.clear()