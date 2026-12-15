raw_tags = "Python，AI,RAG"

normalized = raw_tags.replace("，", ",")
parts = normalized.split(",")

print(parts)
