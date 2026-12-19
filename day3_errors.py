import httpx


timeout = httpx.Timeout(
    2.0,
    connect=1.0,
    read=0.05,
)

with httpx.Client(
    base_url="http://127.0.0.1:8765",
    timeout=timeout,
    trust_env=False,
) as client:
    for path in (
        "/health",
        "/documents/999",
        "/slow",
    ):
        try:
            response = client.get(path)

            # HTTP 404 不会在 get() 这一行自动
            # 变成 HTTPStatusError。
            response.raise_for_status()

        except httpx.TimeoutException:
            print(path, "请求超时")

        except httpx.HTTPStatusError as exc:
            print(
                path,
                "HTTP 错误",
                exc.response.status_code,
            )

        except httpx.RequestError:
            print(path, "连接或传输失败")

        else:
            print(
                path,
                "成功",
                response.status_code,
            )