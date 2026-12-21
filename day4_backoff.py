from datetime import (
    datetime,
    timedelta,
    timezone,
)

from email.utils import format_datetime

from policies import (
    Settings,
    retry_after_seconds,
    retry_delay,
)


settings = Settings(
    backoff_base=0.2,
    backoff_cap=1.0,
)

for attempt in range(1, 6):
    print(
        attempt,
        round(
            retry_delay(attempt, settings),
            3,
        ),
    )

print(
    "秒数形式：",
    retry_after_seconds("5"),
)

future = (
    datetime.now(timezone.utc)
    + timedelta(seconds=30)
)

print(
    "日期形式：",
    retry_after_seconds(
        format_datetime(
            future,
            usegmt=True,
        )
    ),
)

print(
    "无效头：",
    retry_after_seconds("not-a-date"),
)

print(
    "服务端要求 5 秒：",
    retry_delay(
        1,
        settings,
        "5",
    ),
)