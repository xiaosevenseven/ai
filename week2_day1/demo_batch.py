import document_service

documents = []

document_service.add_document(
    documents,
    "Python 入门",
    "python,基础",
)

document_service.add_document(
    documents,
    "Agent 入门",
    "agent,ai",
)

statistics = document_service.get_statistics(documents)

print(statistics["total"])
print(statistics["tag_counts"])