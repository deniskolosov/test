# Async Practice Exercises - Blog API

Quick async exercises to practice key async patterns in 90 minutes total.

---

## Exercise 1: Convert Posts to Async (45 minutes)

**Goal:** Learn core async patterns with SQLAlchemy

### Setup (5 minutes)

```bash
# Install async dependencies
poetry add sqlalchemy[asyncio] asyncpg pytest-asyncio httpx

# Update .env
DATABASE_URL=postgresql+asyncpg://bloguser:blogpassword@localhost:5432/blogdb
```

### Part A: Database Setup (10 minutes)

**Update `app/database.py`:**

```python
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base
import os

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://bloguser:blogpassword@localhost:5432/blogdb")

engine = create_async_engine(DATABASE_URL, echo=True)
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)

Base = declarative_base()

async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
```

### Part B: Convert User Endpoints (15 minutes)

**Update `app/routers/users.py` - Convert to async:**

Key changes:
1. Change `def` to `async def`
2. Change `db: Session` to `db: AsyncSession`
3. Replace `db.query(Model)` with `await db.execute(select(Model))`
4. Add `await` to all db operations: `await db.commit()`, `await db.refresh()`
5. Use `.scalar_one_or_none()` and `.scalars().all()` for results

**Example:**
```python
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

@router.get("/{user_id}", response_model=UserResponse)
async def read_user(user_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).filter(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user
```

**Tasks:**
- [ ] Convert create_user to async
- [ ] Convert read_users to async (with pagination)
- [ ] Convert read_user to async
- [ ] Convert update_user to async
- [ ] Convert delete_user to async

### Part C: Implement Async Posts (15 minutes)

**Complete `app/routers/posts.py` with async patterns:**

```python
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

@router.post("/", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
async def create_post(post: PostCreate, db: AsyncSession = Depends(get_db)):
    # Verify author exists
    result = await db.execute(select(User).filter(User.id == post.author_id))
    author = result.scalar_one_or_none()
    if not author:
        raise HTTPException(status_code=404, detail="Author not found")

    db_post = Post(**post.model_dump())
    db.add(db_post)
    await db.commit()
    await db.refresh(db_post)

    # Eager load author for response
    result = await db.execute(
        select(Post).filter(Post.id == db_post.id).options(selectinload(Post.author))
    )
    return result.scalar_one()

@router.get("/", response_model=list[PostResponse])
async def read_posts(skip: int = 0, limit: int = 10, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Post)
        .options(selectinload(Post.author))
        .offset(skip)
        .limit(limit)
    )
    posts = result.scalars().all()
    return posts
```

**Tasks:**
- [ ] Implement all 5 CRUD endpoints with async
- [ ] Use `selectinload(Post.author)` to eager load relationships
- [ ] Add GET /users/{user_id}/posts/ endpoint

### Part D: Update Tests (10 minutes)

**Update `tests/conftest.py`:**

```python
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from app.main import app
from app.database import Base, get_db

TEST_DATABASE_URL = "sqlite+aiosqlite:///./test.db"

engine = create_async_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

@pytest.fixture
async def db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with TestingSessionLocal() as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

@pytest.fixture
async def client(db):
    async def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db

    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()
```

**Update test files:**
- Add `@pytest.mark.asyncio` to all tests
- Change to `async def`
- Use `await` for client calls

```python
@pytest.mark.asyncio
async def test_create_user(client):
    response = await client.post(
        "/users/",
        json={"email": "test@example.com", "username": "testuser"}
    )
    assert response.status_code == 201
```

**Tasks:**
- [ ] Update all user tests to async
- [ ] Add async tests for posts

### Success Criteria:
- ✅ All endpoints converted to async
- ✅ Uses `select()` instead of `query()`
- ✅ Proper eager loading with `selectinload()`
- ✅ All tests pass with `pytest -v`

---

## Exercise 2: Async External APIs & Background Tasks (45 minutes)

**Goal:** Practice async API calls, concurrency, and background tasks

### Part A: Weather Integration (15 minutes)

**Install httpx:**
```bash
poetry add httpx
```

**Create `app/routers/enrichment.py`:**

```python
from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
import httpx
import asyncio

router = APIRouter(prefix="/enrichment", tags=["enrichment"])

# Simulate external API (use real one if available)
async def fetch_author_reputation(username: str) -> dict:
    """Simulate fetching author reputation from external API"""
    async with httpx.AsyncClient() as client:
        # In real scenario: await client.get(f"https://api.github.com/users/{username}")
        await asyncio.sleep(0.5)  # Simulate API delay
        return {
            "username": username,
            "reputation": 42,
            "badges": ["contributor", "helpful"]
        }

async def fetch_post_sentiment(content: str) -> dict:
    """Simulate sentiment analysis API"""
    async with httpx.AsyncClient() as client:
        await asyncio.sleep(0.3)  # Simulate API delay
        return {
            "sentiment": "positive",
            "score": 0.85
        }

async def fetch_related_topics(title: str) -> list[str]:
    """Simulate topic extraction API"""
    async with httpx.AsyncClient() as client:
        await asyncio.sleep(0.4)  # Simulate API delay
        return ["python", "fastapi", "async", "sqlalchemy"]


@router.get("/posts/{post_id}/enriched")
async def get_enriched_post(post_id: int, db: AsyncSession = Depends(get_db)):
    """
    Get post with enriched data from multiple external APIs
    Uses asyncio.gather for concurrent API calls
    """
    # Fetch post from DB
    result = await db.execute(
        select(Post)
        .filter(Post.id == post_id)
        .options(selectinload(Post.author))
    )
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    # Fetch enrichment data concurrently
    author_rep, sentiment, topics = await asyncio.gather(
        fetch_author_reputation(post.author.username),
        fetch_post_sentiment(post.content),
        fetch_related_topics(post.title)
    )

    return {
        "post": post,
        "author_reputation": author_rep,
        "sentiment": sentiment,
        "related_topics": topics
    }


@router.get("/dashboard")
async def get_dashboard(user_id: int, db: AsyncSession = Depends(get_db)):
    """
    Get dashboard with data from DB and multiple external sources
    Demonstrates mixing DB queries and external API calls
    """
    # Start external API calls (don't await yet)
    reputation_task = fetch_author_reputation("someuser")

    # While APIs are running, query database
    result = await db.execute(
        select(User).filter(User.id == user_id).options(selectinload(User.posts))
    )
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Get post count
    from sqlalchemy import func
    count_result = await db.execute(
        select(func.count(Post.id)).filter(Post.author_id == user_id)
    )
    post_count = count_result.scalar()

    # Now wait for external API
    reputation = await reputation_task

    return {
        "user": user,
        "post_count": post_count,
        "reputation": reputation
    }
```

**Tasks:**
- [ ] Implement enriched post endpoint
- [ ] Use `asyncio.gather()` for concurrent API calls
- [ ] Mix DB queries with external API calls
- [ ] Add error handling for API failures

### Part B: Background Tasks (15 minutes)

**Add to `app/routers/enrichment.py`:**

```python
# Background task functions
async def process_post_analytics(post_id: int):
    """Simulate processing analytics (runs in background)"""
    await asyncio.sleep(2)
    print(f"Analytics processed for post {post_id}")

async def send_notification_email(user_email: str, post_title: str):
    """Simulate sending email notification"""
    await asyncio.sleep(1)
    print(f"Email sent to {user_email} about '{post_title}'")

async def update_search_index(post_id: int):
    """Simulate updating search index"""
    await asyncio.sleep(1.5)
    print(f"Search index updated for post {post_id}")


@router.post("/posts/", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
async def create_post_with_background(
    post: PostCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """
    Create post and queue background tasks
    Background tasks run after response is sent
    """
    # Create post
    db_post = Post(**post.model_dump())
    db.add(db_post)
    await db.commit()
    await db.refresh(db_post)

    # Fetch author for notification
    result = await db.execute(select(User).filter(User.id == post.author_id))
    author = result.scalar_one()

    # Queue background tasks (executed after response)
    background_tasks.add_task(process_post_analytics, db_post.id)
    background_tasks.add_task(send_notification_email, author.email, db_post.title)
    background_tasks.add_task(update_search_index, db_post.id)

    # Eager load for response
    result = await db.execute(
        select(Post).filter(Post.id == db_post.id).options(selectinload(Post.author))
    )
    return result.scalar_one()
```

**Tasks:**
- [ ] Implement post creation with background tasks
- [ ] Queue multiple background tasks
- [ ] Verify tasks run after response is sent

### Part C: Batch Operations (15 minutes)

**Add to `app/routers/enrichment.py`:**

```python
@router.post("/posts/bulk-enrich")
async def bulk_enrich_posts(post_ids: list[int], db: AsyncSession = Depends(get_db)):
    """
    Enrich multiple posts concurrently
    Demonstrates handling multiple async operations
    """
    # Fetch all posts
    result = await db.execute(
        select(Post)
        .filter(Post.id.in_(post_ids))
        .options(selectinload(Post.author))
    )
    posts = result.scalars().all()

    if not posts:
        raise HTTPException(status_code=404, detail="No posts found")

    # Enrich all posts concurrently
    enrichment_tasks = [
        asyncio.gather(
            fetch_author_reputation(post.author.username),
            fetch_post_sentiment(post.content),
            fetch_related_topics(post.title)
        )
        for post in posts
    ]

    enrichments = await asyncio.gather(*enrichment_tasks)

    # Combine results
    enriched_posts = []
    for post, (author_rep, sentiment, topics) in zip(posts, enrichments):
        enriched_posts.append({
            "post": post,
            "author_reputation": author_rep,
            "sentiment": sentiment,
            "related_topics": topics
        })

    return {"enriched_posts": enriched_posts, "total": len(enriched_posts)}


@router.get("/posts/trending")
async def get_trending_posts(db: AsyncSession = Depends(get_db)):
    """
    Get trending posts with concurrent enrichment
    Combines DB query optimization with external API calls
    """
    # Get top posts (with efficient query)
    result = await db.execute(
        select(Post)
        .options(selectinload(Post.author))
        .order_by(Post.created_at.desc())
        .limit(5)
    )
    posts = result.scalars().all()

    # Enrich all posts concurrently
    enrichments = await asyncio.gather(*[
        fetch_post_sentiment(post.content) for post in posts
    ])

    return [
        {"post": post, "sentiment": sentiment}
        for post, sentiment in zip(posts, enrichments)
    ]
```

**Tasks:**
- [ ] Implement bulk enrichment endpoint
- [ ] Use nested `asyncio.gather()` for multiple posts
- [ ] Handle concurrent operations efficiently
- [ ] Add proper error handling

### Part D: Error Handling & Timeouts (Optional - if time allows)

```python
@router.get("/posts/{post_id}/enriched-safe")
async def get_enriched_post_safe(post_id: int, db: AsyncSession = Depends(get_db)):
    """
    Enriched post with proper error handling and timeouts
    """
    # Fetch post
    result = await db.execute(
        select(Post).filter(Post.id == post_id).options(selectinload(Post.author))
    )
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    # Fetch enrichments with timeout and error handling
    try:
        author_rep, sentiment, topics = await asyncio.wait_for(
            asyncio.gather(
                fetch_author_reputation(post.author.username),
                fetch_post_sentiment(post.content),
                fetch_related_topics(post.title),
                return_exceptions=True  # Don't fail if one API fails
            ),
            timeout=2.0  # 2 second timeout
        )
    except asyncio.TimeoutError:
        # Provide fallback data if APIs timeout
        author_rep = {"username": post.author.username, "reputation": 0}
        sentiment = {"sentiment": "unknown", "score": 0}
        topics = []

    # Handle individual API failures
    if isinstance(author_rep, Exception):
        author_rep = {"username": post.author.username, "reputation": 0}
    if isinstance(sentiment, Exception):
        sentiment = {"sentiment": "unknown", "score": 0}
    if isinstance(topics, Exception):
        topics = []

    return {
        "post": post,
        "author_reputation": author_rep,
        "sentiment": sentiment,
        "related_topics": topics
    }
```

### Success Criteria:
- ✅ Concurrent API calls with `asyncio.gather()`
- ✅ Background tasks working correctly
- ✅ Bulk operations processing multiple items
- ✅ Proper error handling and timeouts
- ✅ Mix of DB queries and external APIs

---

## Quick Reference: Key Async Patterns Practiced

| Pattern | Exercise | Location |
|---------|----------|----------|
| AsyncSession & async_sessionmaker | 1-A | database.py |
| async def endpoints | 1-B, 1-C | routers/*.py |
| await db.execute(select()) | 1-B, 1-C | All endpoints |
| selectinload (eager loading) | 1-C | Posts endpoints |
| AsyncClient testing | 1-D | tests/*.py |
| httpx.AsyncClient | 2-A | enrichment.py |
| asyncio.gather (concurrent) | 2-A, 2-C | enrichment.py |
| BackgroundTasks | 2-B | enrichment.py |
| Nested gather | 2-C | bulk_enrich |
| asyncio.wait_for (timeout) | 2-D | enriched-safe |
| return_exceptions | 2-D | enriched-safe |

---

## Testing Your Implementation

```bash
# Run async tests
poetry run pytest -v -k asyncio

# Test specific endpoint
poetry run pytest tests/test_posts.py::test_create_post -v

# Run all tests
poetry run pytest -v
```

**Manual testing with Swagger UI:**
1. Start app: `poetry run uvicorn app.main:app --reload`
2. Open: http://localhost:8000/docs
3. Test enrichment endpoints to see async in action
4. Monitor console for background task logs

---

## Time Breakdown

- Exercise 1 (Async CRUD): 45 min
  - Setup: 5 min
  - Database: 10 min
  - Users: 15 min
  - Posts: 15 min
  - Tests: 10 min (optional)

- Exercise 2 (APIs & Tasks): 45 min
  - Weather API: 15 min
  - Background Tasks: 15 min
  - Batch Operations: 15 min

**Total: 90 minutes**

---

## What You'll Learn

✅ AsyncSession and async database setup
✅ Converting sync to async endpoints
✅ Using select() with await instead of query()
✅ Eager loading with selectinload()
✅ Async testing with AsyncClient
✅ Concurrent API calls with asyncio.gather()
✅ Background tasks with BackgroundTasks
✅ Mixing DB queries with external APIs
✅ Batch processing multiple async operations
✅ Error handling and timeouts in async code

Good luck! 🚀
