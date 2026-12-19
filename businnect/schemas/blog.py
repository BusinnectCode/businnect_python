from typing import List, Optional

from pydantic import BaseModel


class BlogAuthor(BaseModel):
    username: str
    business_name: Optional[str] = None
    profile_image: Optional[str] = None
    is_verified: bool = False


class BlogResponse(BaseModel):
    """A published article, as any reader sees it. The body is empty in a list."""

    id: Optional[str] = None
    title: str
    slug: str
    body: str
    category: str
    summary: Optional[str] = None
    cover: Optional[str] = None
    is_featured: bool
    is_unlisted: bool = False
    language: Optional[str] = None
    published_at: str
    updated_at: Optional[str] = None
    vote_count: int = 0
    author: Optional[BlogAuthor] = None


BlogItem = BlogResponse


class BlogListResponse(BaseModel):
    list: List[BlogResponse]
    total_list: int
    total_pages: int


class MyBlog(BaseModel):
    """One of your own articles. The status is DRAFT, PENDING_REVIEW, APPROVED or REJECTED."""

    id: str
    title: str
    slug: str
    body: str
    category: str
    summary: Optional[str] = None
    cover: Optional[str] = None
    is_featured: bool = False
    is_unlisted: bool = False
    language: Optional[str] = None
    status: str
    rejection_reason: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    published_at: Optional[str] = None


class MyBlogListResponse(BaseModel):
    list: List[MyBlog]
    total_list: int
    total_pages: int


class UploadedFile(BaseModel):
    id: str
    # The link of the stored image.
    file: str
    file_public_id: Optional[str] = None
    file_type: Optional[str] = None
    name: Optional[str] = None
    description: Optional[str] = None
    priority: int = 0
    created_at: Optional[str] = None
