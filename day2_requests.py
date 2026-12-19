import httpx


with httpx.Client(
    base_url="http://127.0.0.1:8765",
    timeout=2.0,
    headers={
        "Accept": "application/json",
        "X-Learning-Week": "4",
    },
    trust_env=False,
) as client:
    # 1. GET：通过 params 传递查询参数。
    response = client.get(
        "/documents",
        params={
            "keyword": "python",
            "limit": 1,
        },
    )

    response.raise_for_status()
    data = response.json()

    print(
        response.request.method,
        response.request.url,
    )
    print(response.headers["content-type"])
    print(data)

    # 2. POST：通过 json 传递 Python 对象。
    payload = {
        "title": "我的第一篇笔记",
        "tags": ["python", "http"],
    }

    response = client.post(
        "/echo",
        json=payload,
    )

    response.raise_for_status()

    print(
        response.request.headers["content-type"]
    )
    print(response.json())

    # 3. 构造请求，观察特殊字符如何编码。
    # build_request 只构造，不发送。
    request = client.build_request(
        "GET",
        "/documents",
        params={
            "keyword": "Python 入门&Agent",
        },
    )

    print(request.url)