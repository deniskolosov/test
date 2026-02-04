from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import Post, User
from app.schemas import PostCreate, PostUpdate, PostResponse

router = APIRouter(
    prefix="/posts",
    tags=["posts"]
)


# TODO: Implement Post CRUD endpoints
#
# Required endpoints:
#
# 1. POST /posts/ - Create a new post
#    - Status code: 201
#    - Response model: PostResponse
#    - Validate that author_id exists
#    - Return created post with author information
#
# 2. GET /posts/ - List all posts with pagination
#    - Query params: skip (default 0), limit (default 10)
#    - Response model: List[PostResponse]
#    - Include author information for each post
#
# 3. GET /posts/{post_id} - Get a single post
#    - Response model: PostResponse
#    - Raise 404 if post not found
#    - Include author information
#
# 4. PUT /posts/{post_id} - Update a post
#    - Response model: PostResponse
#    - Use model_dump(exclude_unset=True) for partial updates
#    - Raise 404 if post not found
#
# 5. DELETE /posts/{post_id} - Delete a post
#    - Status code: 204
#    - Raise 404 if post not found
#
# 6. GET /users/{user_id}/posts/ - Get all posts by a specific user
#    - Response model: List[PostResponse]
#    - Query params: skip, limit for pagination
#    - Raise 404 if user not found

# Example structure:
#
@router.post("/", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
def create_post(post: PostCreate, db: Session = Depends(get_db)):
    exists = db.query(User).filter(User.id == post.author_id).first()
    if not exists:
        raise HTTPException(status_code=400, detail="User not found")
    db_post = Post(**post.model_dump())
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    return db_post


@router.get("/", response_model=list[PostResponse])
def read_posts(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    return db.query(Post).offset(skip).limit(limit).all()

