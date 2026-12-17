import logging

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)

document_id = 3
document_count = 10

logger.info(
    "document_added id=%d total=%d",
    document_id,
    document_count,
)