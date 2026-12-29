from fastapi import Request
from fastapi.responses import JSONResponse


class DomainError(Exception):
    """Base class: a subclass only has to choose its status code."""

    status_code = 400

    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


class NotFoundError(DomainError):
    """The resource does not exist, or belongs to another user."""

    status_code = 404


class DuplicateError(DomainError):
    """A unique value is already used."""

    status_code = 409


async def domain_error_handler(request: Request, exc: DomainError) -> JSONResponse:
    """Give every domain error the same JSON format."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": type(exc).__name__,
            "message": exc.message,
            "status_code": exc.status_code,
        },
    )
