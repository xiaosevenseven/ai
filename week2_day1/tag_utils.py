def parse_tags(raw_tags):
    tags = []
    seen = set()

    # 将中文逗号替换为英文逗号，再拆分。
    parts = raw_tags.replace("，", ",").split(",")

    for part in parts:
        tag = part.strip().casefold()

        # 忽略空标签。
        if not tag:
            continue

        # 集合负责判重，列表负责保留首次出现顺序。
        if tag not in seen:
            tags.append(tag)
            seen.add(tag)

    return tags
