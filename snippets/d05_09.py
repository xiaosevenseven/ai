def parse_tags(raw_tags):
    tags = []
    seen = set()

    normalized_text = raw_tags.replace("，", ",")
    parts = normalized_text.split(",")

    for part in parts:
        tag = part.strip().casefold()

        if not tag:
            continue

        if tag not in seen:
            tags.append(tag)
            seen.add(tag)

    return tags


result = parse_tags(" Python, AI,python，RAG, ,ai ")

print(result)
