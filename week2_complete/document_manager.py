import logging

logger = logging.getLogger(__name__)


def parse_tag(raw_tags):
    tags = []
    seen = set()

    for part in raw_tags.replace("，", ",").split(","):
        tag = part.strip().casefold()

        if tag and tag not in seen:
            tags.append(tag)
            seen.add(tag)

    return tags


class DocumentManager:
    def __init__(self, store):
        self.store = store
        self.documents = store.load()

    def add(self, title, raw_tags):
        title = title.strip()

        if not title:
            raise ValueError("标题不能为空")

        next_id = 1

        for existing in self.documents:
            if existing["id"] >= next_id:
                next_id = existing["id"] + 1

        document = {
            "id": next_id,
            "title": title,
            "tags": parse_tag(raw_tags),
        }
        candidate = self.documents.copy()
        candidate.append(document)

        # 保存成功后再更新内存中的文档列表。
        self.store.save(candidate)
        self.documents = candidate

        logger.info("document_added id=%d", next_id)
        return document

    def search(self, keyword):
        keyword = keyword.strip().casefold()

        if not keyword:
            return []

        results = []

        for document in self.documents:
            matched = (
                    keyword in document["title"].casefold()
            )

            if not matched:
                for tag in document["tags"]:
                    if keyword in tag.casefold():
                        matched = True
                        break

            if matched:
                results.append(document)

        return results

    def statistics(self):
        counts = {}
        untagged = 0

        for document in self.documents:
            if not document["tags"]:
                untagged += 1

            for tag in document["tags"]:
                counts[tag] = counts.get(tag, 0) + 1

        return {
            "total": len(self.documents),
            "untagged": untagged,
            "tag_counts": counts,
        }
