from __future__ import annotations

import base64

from ..schemas import UploadedFile


class FileResource:
    def __init__(self, client):
        self._client = client

    def upload(self, data: bytes, mime_type: str = "image/png") -> UploadedFile:
        """Stores an image and returns its link, for a blog cover or an image inside an article."""
        link = f"data:{mime_type};base64,{base64.b64encode(data).decode('ascii')}"
        response = self._client._request("POST", "/api/v1/client/file", files={"file": (None, link)})
        return UploadedFile(**response.json())
