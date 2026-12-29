from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth import (
    authenticate_user,
    create_access_token,
    get_current_user,
    hash_password,
)
from app.database import get_db
from app.exceptions import DuplicateError
from app.models import User
from app.schemas import (
    DomainErrorResponse,
    HTTPErrorResponse,
    TokenResponse,
    UserCreate,
    UserResponse,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create an account",
    responses={
        409: {
            "model": DomainErrorResponse,
            "description": "The username or email is already registered",
            "content": {
                "application/json": {
                    "example": {
                        "error": "DuplicateError",
                        "message": "Username or email already registered",
                        "status_code": 409,
                    }
                }
            },
        }
    },
)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    """
    Register a new user.

    - **username**: unique, 3 to 50 characters
    - **email**: unique, 5 to 200 characters
    - **password**: at least 8 characters and at most 72 bytes; only its hash is saved
    """
    user = User(
        username=payload.username,
        email=payload.email,
        hashed_password=hash_password(payload.password),
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:  # a unique column already has this value
        db.rollback()
        raise DuplicateError("Username or email already registered")
    db.refresh(user)
    return user


@router.post(
    "/token",
    response_model=TokenResponse,
    summary="Log in",
    responses={
        401: {
            "model": HTTPErrorResponse,
            "description": "Wrong username or password",
            "content": {
                "application/json": {
                    "example": {"detail": "Incorrect username or password"}
                }
            },
        }
    },
)
def login(
    form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)
):
    """
    Exchange a username and password for an access token.

    - Send **form fields**, not JSON
    - The token expires, and then you have to log in again
    - In Swagger UI, the **Authorize** button does this for you
    """
    user = authenticate_user(db, form.username, form.password)
    if user is None:
        # Same message for both cases, so nobody can test which usernames exist
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return TokenResponse(access_token=create_access_token(user.username))


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get my profile",
    responses={
        401: {
            "model": HTTPErrorResponse,
            "description": "The token is missing, invalid or expired",
        }
    },
)
def read_me(current_user: User = Depends(get_current_user)):
    """
    Return the profile of the logged-in user.

    - Requires a valid token
    - Never includes the password or its hash
    """
    return current_user
