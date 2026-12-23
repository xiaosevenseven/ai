import time
from uuid import uuid4

import httpx


def demo(
    base_url="http://127.0.0.1:8000",
):
    # 同一次业务请求的重试继续使用这个键。
    key = uuid4().hex

    body = {
        "text": (
            "后台任务让请求可以先返回。"
            "任务结果保存在数据库。"
            "重复执行需要幂等保护。"
        ),
        "max_chars": 25,
    }

    with httpx.Client(
        base_url=base_url,
        timeout=10,
        trust_env=False,
    ) as client:
        accepted = client.post(
            "/api/v1/summary-jobs",
            json=body,
            headers={
                "Idempotency-Key": key,
            },
        )

        accepted.raise_for_status()

        print(
            "提交结果：",
            accepted.status_code,
            accepted.json(),
        )

        location = accepted.headers["Location"]

        repeated = client.post(
            "/api/v1/summary-jobs",
            json=body,
            headers={
                "Idempotency-Key": key,
            },
        )

        repeated.raise_for_status()

        assert (
            repeated.json()["job"]["id"]
            == accepted.json()["job"]["id"]
        )

        deadline = time.monotonic() + 30

        while time.monotonic() < deadline:
            response = client.get(location)
            response.raise_for_status()

            job = response.json()

            if job["status"] != "pending":
                print(
                    "最终结果：",
                    job,
                )

                return job

            time.sleep(0.2)

        raise RuntimeError(
            "任务仍未终结。检查 Worker、"
            "数据库路径、队列名称，"
            "再使用派发接口恢复。"
        )


if __name__ == "__main__":
    demo()