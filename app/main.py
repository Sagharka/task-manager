from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.exceptions import DomainError, domain_error_handler
from app.routers import auth, tasks

DESCRIPTION = """
Manage your personal tasks. Every user sees **only their own tasks**.

## How to use it

1. Create an account with `POST /auth/register`
2. Click **Authorize** and log in with your username and password
3. Create and manage your tasks

## Error codes

| Code | Meaning |
|------|---------|
| `401` | Wrong login, or the token is missing, invalid or expired |
| `404` | The task does not exist or belongs to another user |
| `409` | The username or email is already registered |
| `422` | The data that was sent is not valid |
"""

TAGS_METADATA = [
    {"name": "auth", "description": "Register, log in and see your profile."},
    {"name": "tasks", "description": "Manage your own tasks. **Login required.**"},
    {"name": "health", "description": "Check that the API is running."},
]

# The routers import app.models, so both tables are already registered on Base
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI-Ready Task Manager API",
    description=DESCRIPTION,
    version="1.0.0",
    openapi_tags=TAGS_METADATA,
)

# Only this local front end may call the API from a browser (never "*")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501"],
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

# Registered for the base class, so it also handles every subclass
app.add_exception_handler(DomainError, domain_error_handler)

app.include_router(auth.router)
app.include_router(tasks.router)


@app.get("/health", tags=["health"], summary="Health check")
def health():
    """
    Return the status of the API.

    - Does not require a token
    """
    return {"status": "healthy"}
