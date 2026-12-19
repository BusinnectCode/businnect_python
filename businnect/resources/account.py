from __future__ import annotations

from typing import Optional

from ..schemas import CommunityListResponse, Me


class AccountResource:
    def __init__(self, client):
        self._client = client

    def me(self) -> Me:
        """The username the token belongs to."""
        return Me(**self._client._request("GET", "/api/v1/client/me").json())

    def communities(self, skip: Optional[int] = None, limit: Optional[int] = None) -> CommunityListResponse:
        """The communities you are a member of."""
        response = self._client._request("GET", "/api/v1/client/community/list", params={"skip": skip, "limit": limit})
        return CommunityListResponse(**response.json())

    def revoke_token(self) -> None:
        """Revokes the token this client uses. Every later call answers 401."""
        self._client._request("DELETE", "/api/v1/client/api-token")
