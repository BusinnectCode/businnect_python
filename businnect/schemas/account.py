from typing import List, Optional

from pydantic import BaseModel


class Me(BaseModel):
    username: str


class Community(BaseModel):
    id: Optional[str] = None
    name: str
    display_name: Optional[str] = None
    description: Optional[str] = None
    image: Optional[str] = None
    is_private: bool = False
    user_is_owner: bool = False
    total_members: int = 0
    # MEMBERS, or MODERATORS when only the owner and moderators may start a post.
    post_policy: str = "MEMBERS"
    # Empty means every tag may be used.
    allowed_tags: List[str] = []
    created_at: Optional[str] = None


class CommunityListResponse(BaseModel):
    list: List[Community]
    total_list: int
    total_pages: int
