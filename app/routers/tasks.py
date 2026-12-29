from typing import List

from fastapi import APIRouter, BackgroundTasks, Depends, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.exceptions import NotFoundError
from app.models import Task, User
from app.schemas import (
    DomainErrorResponse,
    HTTPErrorResponse,
    MessageResponse,
    SuggestionResponse,
    TaskCreate,
    TaskResponse,
    TaskUpdate,
)

# Every endpoint of this router needs a token, so 401 is documented for all
router = APIRouter(
    prefix="/tasks",
    tags=["tasks"],
    responses={
        401: {
            "model": HTTPErrorResponse,
            "description": "The token is missing, invalid or expired",
        }
    },
)

NOT_FOUND = {
    404: {
        "model": DomainErrorResponse,
        "description": "The task does not exist or belongs to another user",
    }
}


# ---------- Helpers ----------


def get_owned_task(task_id: int, user: User, db: Session) -> Task:
    """Find a task of this user.

    A task of another user gives the same 404 as a missing one, so nobody can
    find out which task IDs exist.
    """
    query = select(Task).where(Task.id == task_id, Task.owner_id == user.id)
    task = db.scalars(query).first()
    if task is None:
        raise NotFoundError(f"Task {task_id} not found")
    return task


def notify_task_created(username: str, task_id: int, title: str) -> None:
    """Background task: simulate a notification with a printed message."""
    print(f"[notification] {username} created task {task_id}: {title}", flush=True)


# ---------- Endpoints ----------


@router.post(
    "/",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a task",
)
def create_task(
    payload: TaskCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Create a task that belongs to the logged-in user.

    - **title**: required, 1 to 200 characters
    - **description**: optional, up to 500 characters
    - **completed**: optional, `false` by default
    - A notification is printed in the background, after the response
    """
    task = Task(**payload.model_dump(), owner_id=current_user.id)
    db.add(task)
    db.commit()
    db.refresh(task)
    # Scheduled only after the commit succeeded. It gets plain values, because
    # the database session may be closed when the background task runs.
    background_tasks.add_task(
        notify_task_created, current_user.username, task.id, task.title
    )
    return task


@router.get("/", response_model=List[TaskResponse], summary="List my tasks")
def list_tasks(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    """
    Return the tasks of the logged-in user.

    - Tasks of other users are never included
    - The list is empty when there are no tasks
    """
    query = select(Task).where(Task.owner_id == current_user.id).order_by(Task.id)
    return db.scalars(query).all()


@router.get(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Get one task",
    responses=NOT_FOUND,
)
def get_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Return one task of the logged-in user.

    - **task_id**: the `id` returned when the task was created
    """
    return get_owned_task(task_id, current_user, db)


@router.patch(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Update part of a task",
    responses=NOT_FOUND,
)
def update_task(
    task_id: int,
    payload: TaskUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Change only the fields that are sent.

    - **title** and **completed** cannot be `null`
    - **description** can be `null`, which clears it
    - Fields that are not sent keep their value
    """
    task = get_owned_task(task_id, current_user, db)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(task, field, value)
    db.commit()
    db.refresh(task)
    return task


@router.delete(
    "/{task_id}",
    response_model=MessageResponse,
    summary="Delete a task",
    responses=NOT_FOUND,
)
def delete_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Delete a task of the logged-in user.

    - This cannot be undone
    - Deleting the same task again returns `404`
    """
    task = get_owned_task(task_id, current_user, db)
    db.delete(task)
    db.commit()
    return {"message": f"Task {task_id} deleted"}


@router.get(
    "/{task_id}/suggest",
    response_model=SuggestionResponse,
    summary="Get a suggestion for a task",
    responses=NOT_FOUND,
)
def suggest(
    task_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Return a suggestion for one task. This is the **AI-ready** endpoint.

    - The task is read from the database; there is no request body
    - The suggestion is a fixed text: **no AI model is called**
    - A real model can replace the text later without changing the response
    """
    task = get_owned_task(task_id, current_user, db)
    return {
        "task_id": task.id,
        "task_title": task.title,
        "suggestion": "Break this task into smaller steps and start with the easiest.",
        "source": "mock-ai",
        "note": "Placeholder: this is a fixed text and no AI model was called.",
    }
