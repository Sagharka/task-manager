from pydantic import BaseModel, ConfigDict, Field, field_validator


class UserCreate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "username": "sara",
                    "email": "sara@example.com",
                    "password": "example-password",
                }
            ]
        }
    )

    username: str = Field(min_length=3, max_length=50)
    email: str = Field(
        min_length=5, max_length=200, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    )
    password: str = Field(min_length=8, description="8 characters to 72 bytes")

    @field_validator("password")
    @classmethod
    def fits_bcrypt(cls, value: str) -> str:
        """bcrypt reads only 72 bytes, so reject a longer password, never cut it."""
        # Counted in bytes: one non-English letter can take 2 to 4 of them
        if len(value.encode("utf-8")) > 72:
            raise ValueError("password cannot be longer than 72 bytes")
        if "\x00" in value:
            raise ValueError("password cannot contain null characters")
        return value


class UserResponse(BaseModel):
    """Public profile. It has no password field, so the hash is never returned."""

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [{"id": 1, "username": "sara", "email": "sara@example.com"}]
        },
    )

    id: int
    username: str
    email: str


class TokenResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [{"access_token": "<your token>", "token_type": "bearer"}]
        },
    )

    access_token: str
    token_type: str = "bearer"
