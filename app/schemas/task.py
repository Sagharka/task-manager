from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


def clean_title(value: str) -> str:
    """Remove the spaces around a title and reject one with nothing else in it."""
    value = value.strip()
    if not value:
        raise ValueError("title cannot be blank")
    return value


class TaskCreate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "title": "Prepare the presentation",
                    "description": "Practice the live demo",
                    "completed": False,
                }
            ]
        }
    )

    title: str = Field(min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=500)
    completed: bool = False

    @field_validator("title")
    @classmethod
    def title_has_text(cls, value: str) -> str:
        return clean_title(value)


class TaskUpdate(BaseModel):
    """PATCH: every field is optional; only the fields sent are changed."""

    model_config = ConfigDict(json_schema_extra={"examples": [{"completed": True}]})

    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=500)
    completed: Optional[bool] = None

    # Validators run only for fields that are sent. So title and completed may be
    # left out, but not set to null; description may be null, which clears it.
    @field_validator("title", "completed")
    @classmethod
    def not_null(cls, value):
        if value is None:
            raise ValueError("cannot be null")
        return value

    @field_validator("title")
    @classmethod
    def title_has_text(cls, value: str) -> str:
        return clean_title(value)


class TaskResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "id": 1,
                    "title": "Prepare the presentation",
                    "description": "Practice the live demo",
                    "completed": False,
                    "owner_id": 1,
                }
            ]
        },
    )

    id: int
    title: str
    description: Optional[str] = None
    completed: bool
    owner_id: int


class SuggestionResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "task_id": 1,
                    "task_title": "Prepare the presentation",
                    "suggestion": "Break this task into smaller steps.",
                    "source": "mock-ai",
                    "note": "Placeholder: no AI model was called.",
                }
            ]
        },
    )

    task_id: int
    task_title: str
    suggestion: str
    source: str
    note: str
