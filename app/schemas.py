from pydantic import BaseModel, EmailStr, Field, ConfigDict
from datetime import datetime
from typing import Optional, List, Literal
import uuid


class BaseUserRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, description="Имя пользователя")
    email: EmailStr = Field(..., description="Email пользователя")
    password: str = Field(..., min_length=6, max_length=70, description="Пароль")


class IdResponse(BaseModel):
    id: int


class LoginRequest(BaseUserRequest):
    username: str = Field(..., description="Имя пользователя")
    password: str = Field(..., description="Пароль")


class LoginResponse(BaseModel):
    token: uuid.UUID


class SuccessResponse(BaseModel):
    status: Literal["success"]


class CreateUserRequest(BaseUserRequest):
    pass


class CreateUserResponse(IdResponse):
    pass


class UserResponse(IdResponse):
    username: str
    email: EmailStr
    is_active: bool
    date_joined: datetime

    model_config = ConfigDict(from_attributes=True)


class TagBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)
    slug: str = Field(..., pattern=r"^[a-z0-9-]+$")


class TagCreate(TagBase):
    pass


class TagResponse(IdResponse, TagBase):
    model_config = ConfigDict(from_attributes=True)


class PostBase(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    slug: str = Field(..., pattern=r"^[a-z0-9-]+$")
    content: str = Field(..., min_length=100)
    status: str = Field("draft", pattern="^(draft|published)$")


class PostCreate(PostBase):
    tag_ids: Optional[List[int]] = []


class PostUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=3, max_length=200)
    content: Optional[str] = Field(None, min_length=100)
    status: Optional[str] = Field(None, pattern="^(draft|published)$")
    tag_ids: Optional[List[int]] = None


class PostResponse(IdResponse, PostBase):
    author_id: int
    author_username: str
    created_at: datetime
    updated_at: datetime
    view_count: int
    tags: List[TagResponse] = []

    model_config = ConfigDict(from_attributes=True)


class PostListResponse(BaseModel):
    id: int
    title: str
    author_username: str
    created_at: datetime
    preview: str = Field(..., description="Первые 200 символов текста")

    model_config = ConfigDict(from_attributes=True)


class CommentBase(BaseModel):
    text: str = Field(..., min_length=1, max_length=1000)


class CommentCreate(CommentBase):
    parent_id: Optional[int] = None


class CommentResponse(IdResponse, CommentBase):
    post_id: int
    author_id: int
    author_username: str
    created_at: datetime
    parent_id: Optional[int] = None
    replies: List["CommentResponse"] = []

    model_config = ConfigDict(from_attributes=True)
