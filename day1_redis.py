import asyncio
import os
from uuid import uuid4

from redis.asyncio import Redis
from redis.asyncio.retry import Retry
from redis.backoff import NoBackoff


async def main():
    client = Redis.from_url(                # 连接字符串创建 Redis 客户端实例
        os.getenv(
            "DOCAPI_REDIS_URL",             # 优先读取环境变量，没有则使用默认
            "redis://127.0.0.1:6379/0",
        ),
        decode_responses=True,              # 让 Redis 返回字节码，自动解码成 Python 的字符串
        socket_connect_timeout=1,           # 建立 TCP 连接的超时时间为 1 秒
        socket_timeout=1,                   # 单次命令读写操作的超时时间为 1 秒
        retry=Retry(NoBackoff(), 0),        # 配置重试策略（这里的意思是连接失败时不重试，也不做退避等待）
    )

    # 使用独立键，方便反复运行实验。
    key = f"lesson:{uuid4().hex}"           # 生成唯一的 key
    plain_key = f"{key}:plain"              # 用于存储没有过期时间的数据

    try:
        print("PING：", await client.ping())     # 向 Redis 发送 Ping 命令，测试连接是否正常，正常会返回 True

        await client.set(                       # 写入一个普通的键值对，不设置过期时间
            plain_key,
            "没有过期时间",
        )

        print(
            "未设置过期的 TTL：",
            await client.ttl(plain_key),        # 查询该健的剩余生存时间，对于永不过期的健， Redis 会返回 -1
        )

        # 保存值时，同时设置 2 秒过期时间。
        await client.set(                      # 写入键值对，通过 ex=2 设置过期时间为 2 秒
            key,
            "你好，Redis",
            ex=2,
        )

        print("GET：", await client.get(key))      # 读取该键的值，打印“你好, Redis”。
        print("TTL：", await client.ttl(key))      # 查询剩余过期时间，此时应该返回 2 或 1（取决于执行速度）

        await asyncio.sleep(2.1)                   # 异步休眠 2.1 秒，让上面的键自然过期被 Redis 自动删除

        print(
            "过期后 GET：",
            await client.get(key),                # 再次读取已过期的键：get 会返回 None（键不存在）
        )

        print(
            "过期后 TTL：",
            await client.ttl(key),              # 再次查询 TTL：Redis 对不存在的键返回 -2
        )

    finally:
        try:
            await client.delete(                # 删除本次脚本创建的两个键，保持 Redis 数据库干净（虽然 key 已经自然过期了，但在删一次是安全的幂等操作）
                key,
                plain_key,
            )
        finally:
            await client.aclose()               # 异步关闭 Redis 连接，释放底层 socket 资源，防止连接泄漏


if __name__ == "__main__":
    asyncio.run(main())