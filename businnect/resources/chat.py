from __future__ import annotations

from ..schemas import CreatedWithPublicIdAndLinkResponse


class ChatResource:
    def __init__(self, client):
        self._client = client

    def send_message(self, thread_public_id: str, message: str) -> CreatedWithPublicIdAndLinkResponse:
        """Sends a text message as you to a group you belong to. The id is the one in its address, /chat/thread/{id}."""
        payload = {"thread_public_id": str(thread_public_id), "message": message}
        response = self._client._request("POST", "/api/v1/client/chat/thread/message", json=payload)
        return CreatedWithPublicIdAndLinkResponse(**response.json())
