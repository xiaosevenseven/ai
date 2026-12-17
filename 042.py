import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s %(name)s %(message)s",
)

logger = logging.getLogger(__name__)

logger.debug("用于排查的详细信息")
logger.info("程序正常启动")
logger.warning("出现需要关注的情况")
logger.error("某项操作失败")
logger.critical("程序无法继续提供核心能力")