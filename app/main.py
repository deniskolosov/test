from fastapi import FastAPI
from app.routers import users
from app.routers import posts 
app = FastAPI(
    title="Blog API",
    description="Practice FastAPI Blog API with Users and Posts",
    version="1.0.0"
)

# Include routers
app.include_router(users.router)
app.include_router(posts.router)  # TODO: Uncomment after implementing posts router


@app.get("/")
def read_root():
    return {
        "message": "Welcome to Blog API",
        "docs": "/docs",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}
