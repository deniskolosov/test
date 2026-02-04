# Blog API - Practice Project 1

## Objective
This project simulates a live coding interview scenario. Users CRUD is already implemented. Your task is to implement Posts CRUD with relationships to Users.

## What's Already Done
- User CRUD endpoints (complete)
- Database setup with PostgreSQL
- Docker configuration
- Alembic migrations
- Basic tests for Users

## Your Task
Implement the following Posts functionality:

1. **Post Model** (in `app/models.py`):
   - id (primary key)
   - title (string, required)
   - content (text, required)
   - author_id (foreign key to users)
   - is_published (boolean, default False)
   - created_at, updated_at (timestamps)

2. **Post Schemas** (in `app/schemas.py`):
   - PostBase, PostCreate, PostUpdate, PostResponse
   - PostResponse should include author information

3. **Post Endpoints** (in `app/routers/posts.py`):
   - `POST /posts/` - Create post (201)
   - `GET /posts/` - List posts with pagination (200)
   - `GET /posts/{post_id}` - Get single post (200)
   - `PUT /posts/{post_id}` - Update post (200)
   - `DELETE /posts/{post_id}` - Delete post (204)
   - `GET /users/{user_id}/posts/` - Get posts by user (200)

4. **Tests** (in `tests/test_posts.py`):
   - Test CRUD flow
   - Test 404 for non-existent posts
   - Test relationship with users

## Setup Instructions

### 1. Install Dependencies
```bash
poetry install
```

### 2. Start PostgreSQL with Docker
```bash
docker-compose up -d db
```

### 3. Run Migrations
```bash
# After implementing Post model, create migration:
poetry run alembic revision --autogenerate -m "create posts table"
poetry run alembic upgrade head
```

### 4. Run the Application
```bash
# Option 1: Directly
poetry run uvicorn app.main:app --reload

# Option 2: With Docker
docker-compose up app
```

### 5. Test Your Implementation
```bash
# Run tests
poetry run pytest -v

# Use Swagger UI
# Open http://localhost:8000/docs
```

## Tips for Interview
1. Start by examining the existing User implementation
2. Follow the same patterns for Posts
3. Use `/docs` to test endpoints as you build them
4. Don't forget to import new models in `alembic/env.py`
5. Run tests frequently to catch issues early

## Expected Time
- Model & Schemas: 5-10 minutes
- Endpoints: 15-20 minutes
- Tests: 10-15 minutes
- Total: ~30-45 minutes

Good luck!
