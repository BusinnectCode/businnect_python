from __future__ import annotations

import json
from typing import Optional, Sequence

from ..schemas import CreatedWithPublicIdAndLinkResponse, PostType, VoteResponse

PATH = "/api/v1/client/micropost"


def _text(value) -> str:
    if isinstance(value, bool):
        return str(value).lower()
    if isinstance(value, PostType):
        return value.value
    if isinstance(value, (list, tuple)):
        return json.dumps(list(value), ensure_ascii=False)
    return str(value)


class MicropostResource:
    def __init__(self, client):
        self._client = client

    def create(
        self,
        body: str,
        title: Optional[str] = None,
        post_type: PostType = PostType.TEXT,
        community_name: Optional[str] = None,
        parent_micropost_public_id: Optional[str] = None,
        parent_micropost_comment_public_id: Optional[str] = None,
        allow_comments: Optional[bool] = None,
        is_draft: Optional[bool] = None,
        file: Optional[tuple] = None,
        is_ai_generated: Optional[bool] = None,
        is_promotion: Optional[bool] = None,
        tags: Optional[Sequence[str]] = None,
        external_link: Optional[str] = None,
        poll_options: Optional[Sequence[str]] = None,
        poll_multiple: Optional[bool] = None,
        poll_duration_hours: Optional[int] = None,
        ama_starts_at: Optional[str] = None,
        ama_duration_hours: Optional[int] = None,
        language: Optional[str] = None,
    ) -> CreatedWithPublicIdAndLinkResponse:
        """Creates a post, a comment or a nested response.

        Only body is needed on a comment; a post also needs a title.

        parent_micropost_public_id: the post to comment on.
        parent_micropost_comment_public_id: the comment to respond to, sent together with the post's id.
        allow_comments: left out, your own account setting decides.
        file: (filename, bytes or open file, mime type), for MEDIA posts.
        tags: up to three keys from the fixed tag list in the API guide.
        external_link: the address of a LINK post.
        poll_options: two to six options of a POLL post.
        ama_starts_at: RFC 3339 start time of an AMA post. Left out, it starts now.
        """
        fields = {
            "body": body, "title": title, "post_type": post_type, "community_name": community_name,
            "parent_micropost_public_id": parent_micropost_public_id,
            "parent_micropost_comment_public_id": parent_micropost_comment_public_id,
            "allow_comments": allow_comments, "is_draft": is_draft, "is_ai_generated": is_ai_generated, "is_promotion": is_promotion,
            "tags": tags, "external_link": external_link, "poll_options": poll_options, "poll_multiple": poll_multiple,
            "poll_duration_hours": poll_duration_hours, "ama_starts_at": ama_starts_at, "ama_duration_hours": ama_duration_hours,
            "language": language,
        }
        # A part with no file name is a plain form field.
        parts = {name: (None, _text(value)) for name, value in fields.items() if value is not None}
        if file:
            parts["file"] = file
        return CreatedWithPublicIdAndLinkResponse(**self._client._request("POST", PATH, files=parts).json())

    def delete(self, public_id: str) -> None:
        """Deletes a post or a comment you own."""
        self._client._request("DELETE", PATH, params={"public_id": public_id})

    def vote(self, public_id: str) -> VoteResponse:
        """Votes, or takes your vote back when you already voted."""
        return VoteResponse(**self._client._request("PATCH", PATH + "/vote", params={"public_id": public_id}).json())

    # The names version 0.0.2 used.
    client_create_micropost = create
    client_delete_micropost = delete
    client_vote_micropost = vote
