from __future__ import annotations

from typing import Optional

import requests

from .errors import BusinnectApiError
from .resources import AccountResource, BlogResource, ChatResource, FileResource, MicropostResource, WebhookResource
from .settings import DEFAULT_API_SERVER


class Businnect:
    """Client for the Businnect API. Use it on a server; the token stays there."""

    def __init__(self, api_token: str, base_url: str = DEFAULT_API_SERVER, session: Optional[requests.Session] = None) -> None:
        if not api_token:
            raise ValueError("Businnect needs an api_token")
        self.api_token = api_token
        self.base_url = base_url.rstrip("/")
        self._headers = {"USER-API-TOKEN": api_token}
        self._session = session or requests.Session()

        self.account = AccountResource(self)
        self.blog = BlogResource(self)
        self.chat = ChatResource(self)
        self.file = FileResource(self)
        self.micropost = MicropostResource(self)
        self.webhook = WebhookResource(self)

    def _request(self, method: str, path: str, **kwargs) -> requests.Response:
        """Sends one request. Values that are None are left out of params and json."""
        for name in ("params", "json"):
            if kwargs.get(name) is not None:
                kwargs[name] = {k: v for k, v in kwargs[name].items() if v is not None}
        response = self._session.request(method, self.base_url + path, headers=self._headers, **kwargs)
        if not response.ok:
            raise BusinnectApiError(response)
        return response


def create_client(api_token: str, base_url: str = DEFAULT_API_SERVER, session: Optional[requests.Session] = None) -> Businnect:
    """Creates a client in the same style as the other SDKs."""
    return Businnect(api_token, base_url=base_url, session=session)
