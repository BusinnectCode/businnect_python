from __future__ import annotations

from typing import List, Optional, Sequence
from urllib.parse import quote

from ..schemas import WebhookDelivery, WebhookEndpoint

PATH = "/api/v1/client/outbound-webhooks"


def _one(id: str) -> str:
    return f"{PATH}/{quote(str(id), safe='')}"


class WebhookResource:
    def __init__(self, client):
        self._client = client

    def _endpoint(self, method: str, path: str, payload: Optional[dict] = None) -> WebhookEndpoint:
        return WebhookEndpoint(**self._client._request(method, path, json=payload).json())

    def create(self, name: str, url: str, event_types: Sequence[str], is_active: Optional[bool] = None) -> WebhookEndpoint:
        """The answer holds the signing secret. Store it at once; later reads leave it out."""
        return self._endpoint("POST", PATH, {"name": name, "url": url, "event_types": list(event_types), "is_active": is_active})

    def get(self, id: str) -> WebhookEndpoint:
        return self._endpoint("GET", _one(id))

    def update(self, id: str, name: Optional[str] = None, url: Optional[str] = None, event_types: Optional[Sequence[str]] = None,
               is_active: Optional[bool] = None) -> WebhookEndpoint:
        """Changes only the fields you pass."""
        types = None if event_types is None else list(event_types)
        return self._endpoint("PATCH", _one(id), {"name": name, "url": url, "event_types": types, "is_active": is_active})

    def delete(self, id: str) -> None:
        self._client._request("DELETE", _one(id))

    def deliveries(self, id: str, limit: Optional[int] = None, offset: Optional[int] = None) -> List[WebhookDelivery]:
        response = self._client._request("GET", _one(id) + "/deliveries", params={"limit": limit, "offset": offset})
        return [WebhookDelivery(**row) for row in response.json()["list"]]

    def rotate_secret(self, id: str) -> WebhookEndpoint:
        """Makes a new signing secret. The old one stops working."""
        return self._endpoint("POST", _one(id) + "/rotate-secret", {})

    # Last in the class, so that list() above still means the built-in.
    def list(self) -> List[WebhookEndpoint]:
        return [WebhookEndpoint(**row) for row in self._client._request("GET", PATH).json()]
