import httpx

from response_parser import ResponseContractError
from week4_http.api_client import DocumentApi


def main() -> None:
    timeout = httpx.Timeout(2.0, connect=5)

    with httpx.Client(
        base_url="http://127.0.0.1:8765",
        timeout=timeout,
        follow_redirects=False,
        trust_env=False,
    ) as client:
        api = DocumentApi(client)

        for document_id in (1, 2, 999):
            try:
                document = api.get_document(document_id)
            except httpx.TimeoutException:
                print(document_id, "请求超时")
            except httpx.HTTPStatusError as exc:
                print(document_id, "HTTP 错误", exc.response.status_code)
            except httpx.RequestError:
                print(document_id, "网络请求错误")
            except ResponseContractError as exc:
                print(document_id, "数据错误", exc.kind)
            else:
                print(document.id, document.title)

if __name__ == "__main__":
    main()