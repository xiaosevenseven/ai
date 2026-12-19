import json
import logging
import traceback
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class JsonFormatter(logging.Formatter):
    def format(
        self,
        record: logging.LogRecord,
    ) -> str:
        data: dict[str, Any] = {
            # 日志产生的时间
            "timestamp": datetime.fromtimestamp(
                record.created,
                timezone.utc,
            ).isoformat(),
            # 日志级别
            "level": record.levelname,
            # 哪个模块产生了日志
            "logger": record.name,
            # 发生了什么事件
            "event": record.getMessage(),
            # 属于哪一次操作
            "operation_id": getattr(
                record,
                "operation_id",
                "-",
            ),
        }

        allowed_fields = (
            "document_id",
            "count",
            "duration_ms",
            "error_type",
            "error_count",
        )

        for key in allowed_fields:
            if hasattr(record, key):    # 判断对象是否具有这个属性
                data[key] = getattr(record, key)    # 获取该属性的值

        if record.exc_info and record.exc_info[0]:
            data["error_type"] = (
                record.exc_info[0].__name__
            )

            frames = traceback.extract_tb(
                record.exc_info[2]
            )

            data["stack"] = [
                {
                    "file": Path(frame.filename).name,
                    "line": frame.lineno,
                    "function": frame.name,
                }
                for frame in frames
            ]

        return json.dumps(
            data,
            ensure_ascii=False,
        )


def configure_logging(
    path: str | Path,
) -> None:
    # 将传入的路径统一转为 Path 对象，方便后续使用面向对象方法进行操作路径
    path = Path(path)

    # 自动创建目录
    path.parent.mkdir(
        parents=True,   # 如果父目录的上级目录不存在，也会一并递归创建
        exist_ok=True,  # 如果该目录已经存在，不会抛出报错
    )

    # 创建文件处理器
    handler = logging.FileHandler(
        path,
        encoding="utf-8",
    )

    # 设置日志的输出格式
    handler.setFormatter(JsonFormatter())

    # 应用全局基础日志配置
    logging.basicConfig(
        level=logging.INFO, # 设置日志的最低纪录级别为 INFO，意味着 INFO、WARNING、ERROR 等级的日志会被记录，而 DEBUG 级别的会被忽略
        handlers=[handler], # 将上面创建好的文件处理器挂载到全局日志系统中
        force=True, # 如果之前已经配置过日志系统，强制清除旧的配置并使用当前的新配置
    )