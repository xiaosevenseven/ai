import logging

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)

try:
    int("abc")
except ValueError:
    logger.exception("number_parse_failed")
    print("输入格式不正确，请重新输入。")