import httpx

from response_parser import (
    ResponseContractError,
    parse_document,
)


with httpx.Client(
    base_url="http://127.0.0.1:8765",
    timeout=2.0,
    trust_env=False,
) as client:
    cases = [
        ("/documents/1", 1),
        ("/invalid-json", 1),
        ("/invalid-data", 1),
        ("/documents/1", 2),
        ("/documents/999", 999),
    ]

    for path, expected_id in cases:
        response = client.get(path)

        try:
            document = parse_document(
                response,
                expected_id,
            )

        except httpx.HTTPStatusError as exc:
            print(
                path,
                "http",
                exc.response.status_code,
            )

        except ResponseContractError as exc:
            print(path, exc.kind)

        else:
            print(
                path,
                "ok",
                document.title,
            )