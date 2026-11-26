
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models.task import Task


class TaskRepository:

    def __init__(self, db: Session):

        self.db = db

    def get_all(
        self,
        employee_id: int | None = None,
        status: str | None = None,
        priority: str | None = None,
        search: str | None = None
    ):

        statement = select(Task)

        if employee_id is not None:
            statement = statement.where(
                Task.employee_id == employee_id
            )

        if status:
            statement = statement.where(
                Task.status == status
            )

        if priority:
            statement = statement.where(
                Task.priority == priority
            )

        if search:
            statement = statement.where(
                Task.title.ilike(f"%{search}%")
            )

        statement = statement.order_by(
            Task.created_at.desc(),
            Task.id.desc()
        )

        return self.db.scalars(statement).all()

    def get_by_id(self, task_id: int):

        return self.db.get(Task, task_id)

    def create(self, data: dict):

        task = Task(**data)

        self.db.add(task)
        self.db.flush()

        return task

    def update(self, task: Task, data: dict):

        for key, value in data.items():
            setattr(task, key, value)

        self.db.flush()

        return task

    def delete(self, task: Task):

        self.db.delete(task)
        self.db.flush()

    def get_statistics(self):

        statement = select(
            func.count(Task.id).label("total_tasks"),

            func.count(Task.id).filter(
                Task.status == "pending"
            ).label("pending"),

            func.count(Task.id).filter(
                Task.status == "in_progress"
            ).label("in_progress"),

            func.count(Task.id).filter(
                Task.status == "completed"
            ).label("completed"),

            func.count(Task.id).filter(
                Task.status != "completed",
                Task.due_date < func.current_date()
            ).label("overdue"),

            func.count(Task.id).filter(
                Task.priority == "high",
                Task.status != "completed"
            ).label("high_priority")
        )

        result = self.db.execute(
            statement
        ).mappings().one()

        return dict(result)
