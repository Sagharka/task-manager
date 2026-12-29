# Importing both models here registers both tables on Base and lets the
# User.tasks / Task.owner relationship find the other class.
from app.models.task import Task
from app.models.user import User

__all__ = ["Task", "User"]
