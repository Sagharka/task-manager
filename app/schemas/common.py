from pydantic import BaseModel, ConfigDict, Field


class MessageResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={"examples": [{"message": "Task 1 deleted"}]},
    )

    message: str


class DomainErrorResponse(BaseModel):
    """Body of the 404 and 409 errors."""

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "error": "NotFoundError",
                    "message": "Task 99 not found",
                    "status_code": 404,
                }
            ]
        },
    )

    error: str = Field(description="Name of the exception class")
    message: str = Field(description="Readable explanation")
    status_code: int = Field(description="Same as the HTTP status code")


class HTTPErrorResponse(BaseModel):
    """Body of the 401 errors."""

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={"examples": [{"detail": "Not authenticated"}]},
    )

    detail: str
