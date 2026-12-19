from __future__ import annotations

from typing import Optional

from ..schemas import BlogListResponse, BlogResponse, MyBlog, MyBlogListResponse


class BlogResource:
    def __init__(self, client):
        self._client = client

    def list(self, title: Optional[str] = None, category: Optional[str] = None, language: Optional[str] = None,
             skip: Optional[int] = None, limit: Optional[int] = None) -> BlogListResponse:
        """Lists published articles. This is public data, read through the public route."""
        params = {"title": title, "category": category, "language": language, "skip": skip, "limit": limit}
        return BlogListResponse(**self._client._request("GET", "/api/public/admin/blog/list", params=params).json())

    def get(self, slug: str) -> Optional[BlogResponse]:
        """Reads one published article, or None when there is none with this slug."""
        data = self._client._request("GET", "/api/public/admin/blog", params={"slug": slug}).json()
        return None if data is None else BlogResponse(**data)

    def create(self, title: str, category: str, body: str, cover_image: Optional[str] = None, submit_for_review: bool = False,
               is_unlisted: Optional[bool] = None, language: Optional[str] = None) -> MyBlog:
        """Writes an article of your own. The body is Markdown.

        submit_for_review=True publishes at once, False keeps a private draft. cover_image is a link, such as the one
        from file.upload, or a base64 data URL.
        """
        payload = {"title": title, "category": category, "body": body, "cover_image": cover_image,
                   "submit_for_review": submit_for_review, "is_unlisted": is_unlisted, "language": language}
        return MyBlog(**self._client._request("POST", "/api/v1/client/blog", json=payload).json())

    def update(self, id: str, title: str, category: str, body: str, submit_for_review: bool, cover_image: Optional[str] = None,
               is_unlisted: Optional[bool] = None, language: Optional[str] = None) -> MyBlog:
        """Edits an article of your own. Title, category and body are sent in full; submit_for_review decides the new status."""
        payload = {"id": id, "title": title, "category": category, "body": body, "cover_image": cover_image,
                   "submit_for_review": submit_for_review, "is_unlisted": is_unlisted, "language": language}
        return MyBlog(**self._client._request("PATCH", "/api/v1/client/blog", json=payload).json())

    def list_mine(self, skip: Optional[int] = None, limit: Optional[int] = None) -> MyBlogListResponse:
        """Lists your own articles in every status, newest first."""
        response = self._client._request("GET", "/api/v1/client/blog/list", params={"skip": skip, "limit": limit})
        return MyBlogListResponse(**response.json())

    # The names version 0.0.2 used.
    client_get_admin_blog = get
    client_list_admin_blogs = list
