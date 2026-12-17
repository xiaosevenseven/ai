import tag_utils


def add_document(documents, title, raw_tags):
    clean_title = title.strip()

    if not clean_title:
        return None

    document = {
        "id": len(documents) + 1,
        "title": clean_title,
        "tags": tag_utils.parse_tags(raw_tags),
    }

    documents.append(document)

    return document


def search_documents(documents, keyword):
    keyword = keyword.strip().casefold()

    if not keyword:
        return []

    results = []

    for document in documents:
        matched = keyword in document["title"].casefold()

        if not matched:
            for tag in document["tags"]:
                if keyword in tag:
                    matched = True
                    break

        if matched:
            results.append(document)

    return results


def get_statistics(documents):
    tag_counts = {}
    untagged_count = 0

    for document in documents:
        if not document["tags"]:
            untagged_count += 1

        for tag in document["tags"]:
            tag_counts[tag] = tag_counts.get(tag, 0) + 1

    return {
        "total": len(documents),
        "untagged": untagged_count,
        "tag_counts": tag_counts,
    }
