from pydantic import BaseModel, EmailStr
from datetime import datetime


# User Schemas
class UserBase(BaseModel):
    email: EmailStr
    username: str
    full_name: str | None = None


class UserCreate(UserBase):
    pass


class UserUpdate(BaseModel):
    email: EmailStr | None = None
    username: str | None = None
    full_name: str | None = None
    is_active: bool | None = None


class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# TODO: Implement Post Schemas
# Requirements:
# 1. PostBase - with title, content, is_published (optional, default False)
# 2. PostCreate - inherits from PostBase, add author_id
# 3. PostUpdate - all fields optional (title, content, is_published)
# 4. PostResponse - inherits from PostBase, add id, author_id, created_at, updated_at
#    - Should include nested author: UserResponse
#    - Don't forget: class Config with from_attributes = True

# Example structure:
class PostBase(BaseModel):
    title: str
    content: str
    is_published: bool | None = False 

class PostCreate(PostBase):
    author_id: int

class PostUpdate(BaseModel):
    title: str | None
    content: str | None
    is_published: bool | None

class PostResponse(PostBase):
    id: int 
    author_id: int
    created_at: datetime

    class Config:
        from_attributes = True
