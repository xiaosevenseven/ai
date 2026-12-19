import httpx

from response_parser import parse_document
from schemas import RemoteDocument


def validate_document_id(document_id: int) ->None:
    if type(document_id) is not int or document_id < 0:
        raise ValueError("document_id 必须是正整数")

class DocumentApi:
    def __init__(self, client: httpx.Client):
        self.client = client

    def get_document(self, document_id: int) -> RemoteDocument:
        validate_document_id(document_id)

        response = self.client.get(f"/documents/{document_id}")

        return parse_document(response, expected_id=document_id)



class AsyncDocumentApi:
    def __init__(self, client: httpx.AsyncClient):
        self.client = client

    async def get_document(self, document_id: int) -> RemoteDocument:
        validate_document_id(document_id)
        response = self.client.get(f"/documents/{document_id}")
        return parse_document(response, expected_id=document_id)