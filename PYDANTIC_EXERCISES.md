# Pydantic Practice Exercises - Blog API

Quick Pydantic exercises to practice validation, serialization, and advanced patterns in 90 minutes total.

---

## Exercise 1: Field Validation & Constraints (15 minutes)

**Goal:** Learn Pydantic Field with constraints for robust validation

### Setup (2 minutes)

Make sure you have Pydantic v2 installed:
```bash
poetry add "pydantic>=2.0"
```

### Part A: Basic Field Constraints (6 minutes)

**Update `app/schemas.py` - Add Field validation to existing schemas:**

```python
from pydantic import BaseModel, EmailStr, Field
from datetime import datetime

class UserCreate(UserBase):
    username: str = Field(
        min_length=3,
        max_length=50,
        pattern=r'^[a-zA-Z0-9_-]+$',
        description="Username must be 3-50 chars, alphanumeric, dashes, underscores only"
    )
    full_name: str | None = Field(None, max_length=100)

class PostCreate(PostBase):
    title: str = Field(
        min_length=5,
        max_length=200,
        description="Post title between 5-200 characters"
    )
    content: str = Field(
        min_length=10,
        max_length=10000,
        description="Post content between 10-10000 characters"
    )
    author_id: int = Field(gt=0, description="Author ID must be positive")
```

**Test the validation:**
```python
# This will fail validation
try:
    user = UserCreate(email="test@example.com", username="ab")  # Too short
except ValueError as e:
    print(e)  # String should have at least 3 characters

try:
    post = PostCreate(title="Hi", content="Short", author_id=-1)
except ValueError as e:
    print(e)  # Multiple validation errors
```

**Tasks:**
- [ ] Add Field constraints to UserCreate (username, full_name)
- [ ] Add Field constraints to PostCreate (title, content, author_id)
- [ ] Add constraints to PostUpdate (make all fields optional but validated)
- [ ] Test validation with invalid data

### Part B: Numeric and Date Constraints (7 minutes)

**Create new schema for post statistics:**

```python
from typing import Annotated

class PostStats(BaseModel):
    post_id: int = Field(gt=0)
    view_count: int = Field(ge=0, description="Views must be non-negative")
    like_count: int = Field(ge=0, le=1000000, description="Likes between 0-1M")
    rating: float = Field(ge=0.0, le=5.0, description="Rating 0-5 stars")
    reading_time_minutes: int = Field(ge=1, le=480, description="1-480 minutes")

class PostFilter(BaseModel):
    """Query parameters for filtering posts"""
    skip: int = Field(default=0, ge=0, description="Number of records to skip")
    limit: int = Field(default=10, ge=1, le=100, description="Max 100 records per page")
    min_rating: float | None = Field(None, ge=0.0, le=5.0)
    published_after: datetime | None = None
    published_before: datetime | None = None
```

**Tasks:**
- [ ] Create PostStats schema with numeric constraints
- [ ] Create PostFilter schema for pagination/filtering
- [ ] Add default values where appropriate
- [ ] Test with boundary values (0, max values, etc.)

### Success Criteria:
- ✅ Field constraints prevent invalid data
- ✅ Clear validation error messages
- ✅ Appropriate min/max values for all fields
- ✅ Test cases pass with valid and invalid data

---

## Exercise 2: Custom Field Validators (15 minutes)

**Goal:** Create custom validation logic with field_validator

### Part A: Field-Level Validators (8 minutes)

**Update `app/schemas.py` - Add custom field validators:**

```python
from pydantic import BaseModel, EmailStr, Field, field_validator
import re

class UserCreate(UserBase):
    username: str = Field(min_length=3, max_length=50)

    @field_validator('username')
    @classmethod
    def username_must_be_valid(cls, v: str) -> str:
        """
        Custom username validation:
        - No spaces
        - No special characters except - and _
        - Cannot start/end with - or _
        """
        if ' ' in v:
            raise ValueError('Username cannot contain spaces')

        if not re.match(r'^[a-zA-Z0-9][a-zA-Z0-9_-]*[a-zA-Z0-9]$', v):
            raise ValueError('Username must start/end with alphanumeric, only - and _ allowed')

        # Normalize to lowercase
        return v.lower()

    @field_validator('full_name')
    @classmethod
    def full_name_proper_format(cls, v: str | None) -> str | None:
        """Strip whitespace and capitalize words"""
        if v is None:
            return v
        # Strip extra whitespace and title case
        return ' '.join(v.split()).title()


class PostCreate(PostBase):
    title: str = Field(min_length=5, max_length=200)
    content: str = Field(min_length=10, max_length=10000)

    @field_validator('title')
    @classmethod
    def title_must_be_clean(cls, v: str) -> str:
        """Clean and validate title"""
        # Strip whitespace
        v = v.strip()

        # Check for clickbait patterns
        clickbait_words = ['click here', 'you won\'t believe', 'shocking']
        if any(word in v.lower() for word in clickbait_words):
            raise ValueError('Title contains clickbait phrases')

        # Capitalize first letter
        return v[0].upper() + v[1:] if v else v

    @field_validator('content')
    @classmethod
    def content_must_have_substance(cls, v: str) -> str:
        """Validate content quality"""
        v = v.strip()

        # Check minimum word count
        word_count = len(v.split())
        if word_count < 5:
            raise ValueError(f'Content must have at least 5 words, got {word_count}')

        # Check for spam patterns (all caps)
        if v.isupper() and len(v) > 20:
            raise ValueError('Content cannot be all uppercase (looks like spam)')

        return v
```

**Test validators:**
```python
# Username normalization
user = UserCreate(email="test@example.com", username="JohnDoe")
assert user.username == "johndoe"  # Normalized to lowercase

# Full name formatting
user = UserCreate(email="test@example.com", username="john", full_name="  john   doe  ")
assert user.full_name == "John Doe"  # Cleaned and title-cased

# Title validation
try:
    post = PostCreate(title="You won't believe this!", content="Some content here")
except ValueError as e:
    print(e)  # Clickbait detected!
```

**Tasks:**
- [ ] Add username validator (normalize, format check)
- [ ] Add full_name validator (clean whitespace, title case)
- [ ] Add title validator (clickbait detection, capitalization)
- [ ] Add content validator (word count, spam detection)
- [ ] Test each validator with edge cases

### Part B: Multiple Field Validators (7 minutes)

**Add validators with different modes:**

```python
from pydantic import field_validator, ValidationInfo

class PostUpdate(BaseModel):
    title: str | None = Field(None, min_length=5, max_length=200)
    content: str | None = Field(None, min_length=10)
    is_published: bool | None = None

    @field_validator('title', 'content')
    @classmethod
    def clean_text_fields(cls, v: str | None) -> str | None:
        """Apply to multiple fields - strip whitespace"""
        if v is not None:
            return v.strip()
        return v

    @field_validator('*')
    @classmethod
    def no_all_none(cls, v, info: ValidationInfo):
        """Ensure at least one field is being updated"""
        # This runs for all fields - would need model_validator for this check
        return v


class UserUpdate(BaseModel):
    email: EmailStr | None = None
    username: str | None = Field(None, min_length=3, max_length=50)
    full_name: str | None = None
    is_active: bool | None = None

    @field_validator('username')
    @classmethod
    def username_valid(cls, v: str | None) -> str | None:
        if v is not None:
            v = v.lower().strip()
            if not re.match(r'^[a-zA-Z0-9_-]+$', v):
                raise ValueError('Invalid username format')
        return v

    @field_validator('email', mode='before')
    @classmethod
    def email_lowercase(cls, v):
        """Normalize email before EmailStr validation"""
        if isinstance(v, str):
            return v.lower().strip()
        return v
```

**Tasks:**
- [ ] Create validator that applies to multiple fields
- [ ] Use mode='before' for preprocessing
- [ ] Add ValidationInfo for context-aware validation
- [ ] Test update schemas with partial data

### Success Criteria:
- ✅ Custom validators prevent bad data patterns
- ✅ Data normalization (lowercase, trim, format)
- ✅ Clear, helpful error messages
- ✅ Validators work with optional fields

---

## Exercise 3: Model Validators (15 minutes)

**Goal:** Validate across multiple fields with model_validator

### Part A: Cross-Field Validation (8 minutes)

**Add model-level validators to schemas:**

```python
from pydantic import model_validator
from typing import Self

class PostCreate(PostBase):
    title: str = Field(min_length=5, max_length=200)
    content: str = Field(min_length=10)
    is_published: bool = False
    author_id: int = Field(gt=0)

    @model_validator(mode='after')
    def validate_published_post(self) -> Self:
        """
        If post is published, ensure content meets quality standards
        Cross-field validation: is_published affects content requirements
        """
        if self.is_published:
            # Published posts need more substantial content
            word_count = len(self.content.split())
            if word_count < 20:
                raise ValueError(
                    f'Published posts must have at least 20 words, got {word_count}'
                )

            # Published posts should have meaningful titles
            if self.title.lower() in ['untitled', 'draft', 'test']:
                raise ValueError(
                    'Published posts cannot have placeholder titles'
                )

        return self

    @model_validator(mode='after')
    def validate_content_matches_title(self) -> Self:
        """Ensure title and content are related"""
        # Extract keywords from title
        title_words = set(self.title.lower().split())
        content_words = set(self.content.lower().split())

        # Check for at least some overlap (simple check)
        common_words = title_words & content_words
        # Remove common words
        common_words -= {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for'}

        if len(common_words) == 0 and len(title_words) > 3:
            raise ValueError(
                'Title and content seem unrelated (no common keywords)'
            )

        return self


class DateRangeQuery(BaseModel):
    """Query schema for date range filtering"""
    start_date: datetime
    end_date: datetime

    @model_validator(mode='after')
    def validate_date_range(self) -> Self:
        """Ensure start_date is before end_date"""
        if self.start_date >= self.end_date:
            raise ValueError('start_date must be before end_date')

        # Ensure reasonable range (e.g., max 1 year)
        delta = self.end_date - self.start_date
        if delta.days > 365:
            raise ValueError('Date range cannot exceed 365 days')

        return self


class PasswordChange(BaseModel):
    """Schema for changing password"""
    old_password: str = Field(min_length=8)
    new_password: str = Field(min_length=8, max_length=100)
    confirm_password: str = Field(min_length=8)

    @model_validator(mode='after')
    def validate_passwords(self) -> Self:
        """Validate password requirements"""
        # Check passwords match
        if self.new_password != self.confirm_password:
            raise ValueError('New password and confirmation do not match')

        # Ensure new password is different
        if self.old_password == self.new_password:
            raise ValueError('New password must be different from old password')

        # Check password strength (simple example)
        if not any(c.isupper() for c in self.new_password):
            raise ValueError('Password must contain at least one uppercase letter')

        if not any(c.isdigit() for c in self.new_password):
            raise ValueError('Password must contain at least one digit')

        return self
```

**Test cross-field validation:**
```python
# Published post with insufficient content
try:
    post = PostCreate(
        title="Great Post",
        content="Too short",
        is_published=True,
        author_id=1
    )
except ValueError as e:
    print(e)  # Published posts must have at least 20 words

# Date range validation
try:
    query = DateRangeQuery(
        start_date=datetime(2024, 1, 1),
        end_date=datetime(2023, 1, 1)  # Before start!
    )
except ValueError as e:
    print(e)  # start_date must be before end_date
```

**Tasks:**
- [ ] Add model_validator to PostCreate for published posts
- [ ] Add model_validator to check title/content relationship
- [ ] Create DateRangeQuery schema with date validation
- [ ] Create PasswordChange schema with password rules
- [ ] Test all cross-field validations

### Part B: Pre-Processing with Model Validators (7 minutes)

**Add mode='before' validators for preprocessing:**

```python
class PostCreate(PostBase):
    # ... existing fields ...

    @model_validator(mode='before')
    @classmethod
    def preprocess_input(cls, data: dict) -> dict:
        """
        Preprocess data before field validation
        Useful for data transformation, defaults, etc.
        """
        # If data is from form, might have string booleans
        if isinstance(data.get('is_published'), str):
            data['is_published'] = data['is_published'].lower() in ('true', '1', 'yes')

        # Auto-generate title from content if missing
        if not data.get('title') and data.get('content'):
            # Use first 50 chars of content as title
            content = data['content']
            data['title'] = content[:50].split('.')[0] + '...'

        return data


class UserCreate(UserBase):
    # ... existing fields ...

    @model_validator(mode='before')
    @classmethod
    def normalize_input(cls, data: dict) -> dict:
        """Normalize user input before validation"""
        # Trim all string fields
        for key, value in data.items():
            if isinstance(value, str):
                data[key] = value.strip()

        # Extract username from email if not provided
        if not data.get('username') and data.get('email'):
            email = data['email']
            data['username'] = email.split('@')[0]

        return data
```

**Tasks:**
- [ ] Add mode='before' validator for data preprocessing
- [ ] Handle type coercion (string to bool, etc.)
- [ ] Add smart defaults based on other fields
- [ ] Test with various input formats

### Success Criteria:
- ✅ Cross-field validation working correctly
- ✅ Published posts have higher quality standards
- ✅ Date ranges and passwords properly validated
- ✅ Preprocessing normalizes data before validation

---

## Exercise 4: Serialization & Aliasing (15 minutes)

**Goal:** Master Pydantic serialization, aliases, and field exclusion

### Part A: Model Serialization (7 minutes)

**Add serialization methods to responses:**

```python
from pydantic import ConfigDict

class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

    def to_dict(self) -> dict:
        """Custom serialization method"""
        return self.model_dump()

    def to_json(self) -> str:
        """Serialize to JSON string"""
        return self.model_dump_json()

    def to_dict_exclude_email(self) -> dict:
        """Serialize without sensitive data"""
        return self.model_dump(exclude={'email'})

    def to_dict_public(self) -> dict:
        """Public user profile (limited fields)"""
        return self.model_dump(include={'id', 'username', 'full_name'})


class PostResponse(PostBase):
    id: int
    author_id: int
    created_at: datetime
    updated_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)

    def to_dict_preview(self) -> dict:
        """Serialize for list views (excerpt only)"""
        data = self.model_dump()
        # Truncate content for preview
        if len(data['content']) > 200:
            data['content'] = data['content'][:200] + '...'
        return data

    def to_dict_full(self) -> dict:
        """Full serialization"""
        return self.model_dump()

    def to_dict_minimal(self) -> dict:
        """Minimal data for references"""
        return self.model_dump(include={'id', 'title', 'created_at'})
```

**Test serialization:**
```python
user = UserResponse(
    id=1,
    email="john@example.com",
    username="johndoe",
    is_active=True,
    created_at=datetime.now()
)

# Different serialization formats
print(user.to_dict())  # All fields
print(user.to_dict_public())  # Only: id, username, full_name
print(user.to_json())  # JSON string

post = PostResponse(
    id=1,
    title="Long Post",
    content="..." * 100,
    author_id=1,
    created_at=datetime.now()
)
print(post.to_dict_preview())  # Truncated content
```

**Tasks:**
- [ ] Add custom serialization methods to UserResponse
- [ ] Add custom serialization methods to PostResponse
- [ ] Implement public/private serialization variants
- [ ] Test with model_dump include/exclude options

### Part B: Field Aliases & Serialization (8 minutes)

**Add aliases for API compatibility:**

```python
from pydantic import Field, AliasChoices

class PostCreate(PostBase):
    title: str = Field(min_length=5, max_length=200)
    content: str = Field(min_length=10)
    is_published: bool = Field(
        default=False,
        serialization_alias='published'  # Output as 'published'
    )
    author_id: int = Field(
        gt=0,
        validation_alias='authorId',  # Accept 'authorId' in input
        serialization_alias='authorId'  # Output as 'authorId'
    )


class PostResponse(PostBase):
    id: int
    author_id: int = Field(serialization_alias='authorId')
    created_at: datetime = Field(serialization_alias='createdAt')
    updated_at: datetime | None = Field(None, serialization_alias='updatedAt')
    is_published: bool = Field(serialization_alias='published')

    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True  # Allow both snake_case and camelCase
    )


class UserCreate(UserBase):
    # Support multiple input formats
    email: EmailStr = Field(
        validation_alias=AliasChoices('email', 'emailAddress', 'mail')
    )
    username: str = Field(
        min_length=3,
        validation_alias=AliasChoices('username', 'userName', 'user_name')
    )


class PostFilter(BaseModel):
    """Query params with aliases"""
    skip: int = Field(default=0, ge=0, validation_alias='offset')
    limit: int = Field(default=10, ge=1, le=100, validation_alias='page_size')
    search_query: str | None = Field(None, validation_alias='q')
    author_id: int | None = Field(None, validation_alias='author')

    model_config = ConfigDict(populate_by_name=True)
```

**Test aliases:**
```python
# Input with different field names
post_data = {
    "title": "Test Post",
    "content": "Some content here",
    "authorId": 1,  # camelCase input
    "published": True
}
post = PostCreate(**post_data)

# Serialization with aliases
output = post.model_dump(by_alias=True)
# Output: {"title": "Test Post", "authorId": 1, "published": True}

# Multiple alias choices
user_data = {"mail": "test@example.com", "userName": "john"}
user = UserCreate(**user_data, full_name="John Doe")
```

**Tasks:**
- [ ] Add serialization_alias for camelCase output
- [ ] Add validation_alias for flexible input
- [ ] Use AliasChoices for multiple input formats
- [ ] Test with by_alias=True serialization
- [ ] Configure populate_by_name for flexibility

### Success Criteria:
- ✅ Custom serialization methods working
- ✅ Include/exclude properly filtering fields
- ✅ Aliases working for input and output
- ✅ AliasChoices accepting multiple formats
- ✅ JSON serialization with proper formatting

---

## Exercise 5: Computed Fields (15 minutes)

**Goal:** Create dynamic fields with computed_field decorator

### Part A: Basic Computed Fields (8 minutes)

**Add computed fields to response schemas:**

```python
from pydantic import computed_field

class PostResponse(PostBase):
    id: int
    author_id: int
    created_at: datetime
    updated_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)

    @computed_field
    @property
    def word_count(self) -> int:
        """Calculate word count from content"""
        return len(self.content.split())

    @computed_field
    @property
    def reading_time_minutes(self) -> int:
        """Estimate reading time (200 words per minute)"""
        return max(1, self.word_count // 200)

    @computed_field
    @property
    def summary(self) -> str:
        """Generate content summary (first 150 chars)"""
        if len(self.content) <= 150:
            return self.content
        return self.content[:150].rsplit(' ', 1)[0] + '...'

    @computed_field
    @property
    def is_new(self) -> bool:
        """Check if post was created in last 24 hours"""
        from datetime import datetime, timedelta
        return (datetime.utcnow() - self.created_at) < timedelta(days=1)

    @computed_field
    @property
    def slug(self) -> str:
        """Generate URL-friendly slug from title"""
        import re
        slug = self.title.lower()
        slug = re.sub(r'[^a-z0-9]+', '-', slug)
        slug = slug.strip('-')
        return f"{slug}-{self.id}"


class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

    @computed_field
    @property
    def display_name(self) -> str:
        """Get display name (full_name or username)"""
        return self.full_name or self.username

    @computed_field
    @property
    def account_age_days(self) -> int:
        """Calculate account age in days"""
        from datetime import datetime
        return (datetime.utcnow() - self.created_at).days

    @computed_field
    @property
    def email_domain(self) -> str:
        """Extract domain from email"""
        return self.email.split('@')[1]

    @computed_field
    @property
    def is_verified(self) -> bool:
        """Check if email is from trusted domain"""
        trusted_domains = ['gmail.com', 'outlook.com', 'company.com']
        return self.email_domain in trusted_domains
```

**Test computed fields:**
```python
post = PostResponse(
    id=123,
    title="Introduction to Pydantic",
    content="This is a long post about Pydantic with many words... " * 20,
    is_published=True,
    author_id=1,
    created_at=datetime.now() - timedelta(hours=12)
)

print(post.word_count)  # Auto-calculated
print(post.reading_time_minutes)  # Based on word count
print(post.summary)  # First 150 chars
print(post.is_new)  # True (< 24 hours old)
print(post.slug)  # "introduction-to-pydantic-123"

# Computed fields included in serialization
data = post.model_dump()
print(data['word_count'])  # Included in output!
```

**Tasks:**
- [ ] Add word_count computed field to PostResponse
- [ ] Add reading_time_minutes computed field
- [ ] Add summary computed field (excerpt)
- [ ] Add is_new computed field (date check)
- [ ] Add slug computed field (URL-friendly)
- [ ] Add display_name computed field to UserResponse
- [ ] Add account_age_days computed field
- [ ] Test that computed fields appear in model_dump()

### Part B: Advanced Computed Fields (7 minutes)

**Add computed fields with relationships:**

```python
class PostWithAuthorResponse(PostBase):
    """Post response with nested author and computed stats"""
    id: int
    author_id: int
    created_at: datetime
    author: UserResponse  # Nested relationship

    model_config = ConfigDict(from_attributes=True)

    @computed_field
    @property
    def author_name(self) -> str:
        """Get author's display name"""
        return self.author.display_name

    @computed_field
    @property
    def author_is_verified(self) -> bool:
        """Check if author is verified"""
        return self.author.is_verified

    @computed_field
    @property
    def word_count(self) -> int:
        return len(self.content.split())

    @computed_field
    @property
    def metadata(self) -> dict:
        """Generate metadata for SEO/sharing"""
        return {
            "title": self.title,
            "description": self.content[:150] + '...',
            "author": self.author_name,
            "reading_time": max(1, self.word_count // 200),
            "published": self.is_published
        }


class UserWithStatsResponse(UserResponse):
    """User with post statistics"""
    posts: list[PostResponse] = []  # All user posts

    @computed_field
    @property
    def post_count(self) -> int:
        """Total number of posts"""
        return len(self.posts)

    @computed_field
    @property
    def published_post_count(self) -> int:
        """Count of published posts"""
        return sum(1 for post in self.posts if post.is_published)

    @computed_field
    @property
    def total_word_count(self) -> int:
        """Total words across all posts"""
        return sum(post.word_count for post in self.posts)

    @computed_field
    @property
    def average_post_length(self) -> int:
        """Average word count per post"""
        if self.post_count == 0:
            return 0
        return self.total_word_count // self.post_count

    @computed_field
    @property
    def activity_score(self) -> float:
        """Calculate user activity score"""
        base_score = self.post_count * 10
        published_bonus = self.published_post_count * 5
        word_bonus = min(self.total_word_count / 100, 50)
        return base_score + published_bonus + word_bonus
```

**Tasks:**
- [ ] Create PostWithAuthorResponse with nested computed fields
- [ ] Create UserWithStatsResponse with aggregated stats
- [ ] Add computed field that accesses nested relationships
- [ ] Add computed field that performs calculations on lists
- [ ] Test with complex nested data

### Success Criteria:
- ✅ Computed fields auto-calculate on access
- ✅ Computed fields included in serialization
- ✅ Can access nested relationships in computed fields
- ✅ Can perform aggregations over lists
- ✅ Useful derived data (slugs, summaries, stats)

---

## Exercise 6: Advanced Patterns (15 minutes)

**Goal:** Master discriminated unions, generic models, and ConfigDict

### Part A: Discriminated Unions (8 minutes)

**Create type-safe variants with discriminated unions:**

```python
from typing import Literal
from pydantic import BaseModel, Field, Discriminator

# Different post types with different validation rules
class BlogPost(BaseModel):
    post_type: Literal['blog'] = 'blog'
    title: str = Field(min_length=5, max_length=200)
    content: str = Field(min_length=100)  # Longer requirement
    author_id: int
    tags: list[str] = Field(default_factory=list, max_length=10)

    @model_validator(mode='after')
    def validate_blog_post(self) -> Self:
        """Blog posts need substantial content"""
        if len(self.content.split()) < 50:
            raise ValueError('Blog posts must have at least 50 words')
        return self


class QuickNote(BaseModel):
    post_type: Literal['note'] = 'note'
    title: str = Field(min_length=3, max_length=100)
    content: str = Field(min_length=10, max_length=500)  # Shorter
    author_id: int

    # Notes are always unpublished
    is_published: Literal[False] = False


class NewsArticle(BaseModel):
    post_type: Literal['news'] = 'news'
    title: str = Field(min_length=10, max_length=200)
    content: str = Field(min_length=200)
    author_id: int
    source_url: str  # Required for news
    published_date: datetime

    @field_validator('source_url')
    @classmethod
    def validate_source_url(cls, v: str) -> str:
        """Ensure source URL is valid"""
        if not v.startswith(('http://', 'https://')):
            raise ValueError('Source URL must start with http:// or https://')
        return v


class Tutorial(BaseModel):
    post_type: Literal['tutorial'] = 'tutorial'
    title: str = Field(min_length=10)
    content: str = Field(min_length=200)
    author_id: int
    difficulty: Literal['beginner', 'intermediate', 'advanced']
    estimated_time_minutes: int = Field(ge=5, le=480)
    prerequisites: list[str] = Field(default_factory=list)


# Union type with discriminator
from typing import Union, Annotated

PostVariant = Annotated[
    Union[BlogPost, QuickNote, NewsArticle, Tutorial],
    Field(discriminator='post_type')
]


class CreatePost(BaseModel):
    """Wrapper for creating different post types"""
    post: PostVariant

    @model_validator(mode='after')
    def validate_post_type_permissions(self) -> Self:
        """Different post types might have different permissions"""
        # Example: news articles require special permission
        if isinstance(self.post, NewsArticle):
            # In real app, check user permissions
            pass
        return self


def process_post(post: PostVariant):
    """Type-safe processing based on discriminator"""
    if isinstance(post, BlogPost):
        print(f"Processing blog post with {len(post.tags)} tags")
    elif isinstance(post, QuickNote):
        print("Processing quick note (always private)")
    elif isinstance(post, NewsArticle):
        print(f"Processing news from {post.source_url}")
    elif isinstance(post, Tutorial):
        print(f"Processing {post.difficulty} tutorial")
```

**Test discriminated unions:**
```python
# Valid blog post
blog = BlogPost(
    title="My Blog Post",
    content="This is a long blog post with plenty of content... " * 20,
    author_id=1,
    tags=["python", "pydantic"]
)

# Valid quick note
note = QuickNote(
    title="Quick reminder",
    content="Remember to do this thing",
    author_id=1
)

# Type-safe handling
create_blog = CreatePost(post=blog)
create_note = CreatePost(post=note)

# Correct type is inferred from post_type
post_data = {
    "post": {
        "post_type": "news",
        "title": "Breaking News",
        "content": "..." * 100,
        "author_id": 1,
        "source_url": "https://example.com",
        "published_date": datetime.now()
    }
}
create_post = CreatePost(**post_data)
assert isinstance(create_post.post, NewsArticle)
```

**Tasks:**
- [ ] Create 4 different post type variants
- [ ] Use Literal types for discriminator field
- [ ] Create discriminated union with Field(discriminator=...)
- [ ] Add type-specific validation to each variant
- [ ] Test that correct type is selected based on discriminator

### Part B: ConfigDict and Generic Models (7 minutes)

**Use ConfigDict for model configuration:**

```python
from typing import Generic, TypeVar
from pydantic import ConfigDict, BaseModel

# Configure strict validation
class StrictPostCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,  # Auto-strip strings
        str_min_length=1,  # No empty strings
        validate_default=True,  # Validate default values
        validate_assignment=True,  # Validate on attribute assignment
        extra='forbid'  # Don't allow extra fields
    )

    title: str
    content: str
    author_id: int


# Generic paginated response
T = TypeVar('T')

class PaginatedResponse(BaseModel, Generic[T]):
    """Generic pagination wrapper"""
    items: list[T]
    total: int
    page: int = Field(ge=1)
    page_size: int = Field(ge=1, le=100)

    @computed_field
    @property
    def total_pages(self) -> int:
        """Calculate total pages"""
        return (self.total + self.page_size - 1) // self.page_size

    @computed_field
    @property
    def has_next(self) -> bool:
        """Check if there's a next page"""
        return self.page < self.total_pages

    @computed_field
    @property
    def has_prev(self) -> bool:
        """Check if there's a previous page"""
        return self.page > 1


# Type-safe usage
class UserListResponse(BaseModel):
    """Response for GET /users"""
    data: PaginatedResponse[UserResponse]


class PostListResponse(BaseModel):
    """Response for GET /posts"""
    data: PaginatedResponse[PostResponse]


# Advanced ConfigDict
class SecureUserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
        frozen=True,  # Immutable after creation
        json_schema_extra={
            "examples": [
                {
                    "id": 1,
                    "email": "user@example.com",
                    "username": "johndoe",
                    "full_name": "John Doe",
                    "is_active": True,
                    "created_at": "2024-01-01T00:00:00"
                }
            ]
        }
    )
```

**Test advanced patterns:**
```python
# Strict validation
try:
    post = StrictPostCreate(
        title="Test",
        content="Content",
        author_id=1,
        extra_field="not allowed"  # Will raise error
    )
except ValueError as e:
    print(e)  # Extra fields forbidden

# Generic pagination
users_data = PaginatedResponse[UserResponse](
    items=[user1, user2, user3],
    total=100,
    page=1,
    page_size=10
)
print(users_data.total_pages)  # 10
print(users_data.has_next)  # True

# Immutable model
user = SecureUserResponse(...)
try:
    user.email = "new@example.com"  # Will raise error
except ValueError as e:
    print(e)  # Model is frozen
```

**Tasks:**
- [ ] Create strict model with ConfigDict(extra='forbid')
- [ ] Create generic PaginatedResponse[T] model
- [ ] Use Generic[T] with computed fields
- [ ] Add frozen=True for immutable models
- [ ] Add json_schema_extra for documentation
- [ ] Test type safety with generics

### Success Criteria:
- ✅ Discriminated unions working with correct type inference
- ✅ Type-specific validation for each variant
- ✅ Generic models with type parameters
- ✅ ConfigDict properly configuring models
- ✅ Strict validation preventing invalid data

---

## Quick Reference: Pydantic Patterns Practiced

| Pattern | Exercise | Key Concept |
|---------|----------|-------------|
| Field constraints | 1-A, 1-B | min_length, max_length, gt, ge, le |
| field_validator | 2-A, 2-B | Custom field validation |
| model_validator | 3-A, 3-B | Cross-field validation |
| mode='before' | 3-B | Preprocessing data |
| model_dump | 4-A | Serialization with include/exclude |
| Aliases | 4-B | validation_alias, serialization_alias |
| AliasChoices | 4-B | Multiple input formats |
| computed_field | 5-A, 5-B | Dynamic calculated fields |
| Discriminated unions | 6-A | Type-safe variants with Literal |
| Generic models | 6-B | Generic[T] for reusable types |
| ConfigDict | 6-B | Model configuration options |

---

## Testing Your Implementation

**Test validation with pytest:**

```python
# tests/test_pydantic_validation.py
import pytest
from pydantic import ValidationError
from app.schemas import UserCreate, PostCreate

def test_username_too_short():
    with pytest.raises(ValidationError) as exc:
        UserCreate(email="test@example.com", username="ab")
    assert "at least 3 characters" in str(exc.value)

def test_username_normalization():
    user = UserCreate(email="test@example.com", username="JohnDoe")
    assert user.username == "johndoe"

def test_published_post_validation():
    with pytest.raises(ValidationError) as exc:
        PostCreate(
            title="Test",
            content="Too short",
            is_published=True,
            author_id=1
        )
    assert "at least 20 words" in str(exc.value)

def test_computed_fields():
    post = PostResponse(
        id=1,
        title="Test Post",
        content="This is a test post with some content here.",
        is_published=True,
        author_id=1,
        created_at=datetime.now()
    )
    assert post.word_count == 9
    assert post.reading_time_minutes == 1

def test_discriminated_union():
    blog_data = {
        "post_type": "blog",
        "title": "My Blog",
        "content": "..." * 100,
        "author_id": 1
    }
    post = BlogPost(**blog_data)
    assert isinstance(post, BlogPost)
```

**Run tests:**
```bash
poetry run pytest tests/test_pydantic_validation.py -v
```

**Manual testing with FastAPI:**
```bash
# Start server
poetry run uvicorn app.main:app --reload

# Test with curl
curl -X POST "http://localhost:8000/posts/" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "ab",
    "content": "Too short",
    "author_id": 1
  }'
# Should return validation errors

# Test with valid data
curl -X POST "http://localhost:8000/posts/" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Valid Post Title",
    "content": "This is a proper post with enough content to pass validation rules.",
    "author_id": 1,
    "is_published": true
  }'
```

---

## Time Breakdown

- Exercise 1 (Field Validation): 15 min
  - Basic constraints: 6 min
  - Numeric/date constraints: 7 min
  - Setup: 2 min

- Exercise 2 (Field Validators): 15 min
  - Field-level validators: 8 min
  - Multiple field validators: 7 min

- Exercise 3 (Model Validators): 15 min
  - Cross-field validation: 8 min
  - Preprocessing: 7 min

- Exercise 4 (Serialization): 15 min
  - model_dump methods: 7 min
  - Aliases: 8 min

- Exercise 5 (Computed Fields): 15 min
  - Basic computed fields: 8 min
  - Advanced computed fields: 7 min

- Exercise 6 (Advanced Patterns): 15 min
  - Discriminated unions: 8 min
  - ConfigDict & generics: 7 min

**Total: 90 minutes**

---

## What You'll Learn

✅ Field validation with constraints (min_length, max_length, gt, le, regex)
✅ Custom field validators with @field_validator
✅ Cross-field validation with @model_validator
✅ Data preprocessing with mode='before'
✅ Model serialization (model_dump, include/exclude)
✅ Field aliases (validation_alias, serialization_alias, AliasChoices)
✅ Computed fields with @computed_field
✅ Discriminated unions for type-safe variants
✅ Generic models with Generic[T]
✅ ConfigDict for model configuration
✅ Integration with FastAPI for robust APIs

Good luck! 🚀
