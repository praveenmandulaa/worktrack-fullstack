
from datetime import datetime, date
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


TaskStatus = Literal[
    "pending",
    "in_progress",
    "completed"
]

TaskPriority = Literal[
    "low",
    "medium",
    "high"
]


class TaskBase(BaseModel):

    title: str = Field(
        min_length=3,
        max_length=200
    )

    description: str | None = Field(
        default=None,
        max_length=2000
    )

    employee_id: int = Field(gt=0)

    status: TaskStatus = "pending"

    priority: TaskPriority = "medium"

    due_date: date | None = None


class TaskCreate(TaskBase):
    pass


class TaskUpdate(TaskBase):
    pass


class TaskStatusUpdate(BaseModel):

    status: TaskStatus


class EmployeeSummary(BaseModel):

    id: int
    name: str

    model_config = ConfigDict(
        from_attributes=True
    )


class TaskResponse(TaskBase):

    id: int

    created_by: int

    employee: EmployeeSummary

    created_at: datetime

    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )
