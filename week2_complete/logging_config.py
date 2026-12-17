import logging
from pathlib import Path


def configure_logging(log_dir):
    log_dir = Path(log_dir)

    log_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    logging.basicConfig(
        filename=log_dir / "app.log",
        encoding="utf-8",
        level=logging.INFO,
        format=(
            "%(asctime)s "      # 时间
            "%(levelname)s "    # 日志级别
            "%(name)s "         # logger 名称，通常对应模块
            "%(message)s"       # 日志消息
        ),
        force=True,             # 会重新设置根日志配置，用于我们自己控制的独立命令行程序，并且只在入口配置
    )