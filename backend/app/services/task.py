
from fastapi import HTTPException

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.employee import Employee

from app.repositories.task import TaskRepository

from app.schemas.task import (
    TaskCreate,
    TaskUpdate,
    TaskStatusUpdate
)


class TaskService:

    def __init__(self, db: Session):

        self.db = db
        self.repository = TaskRepository(db)

    def validate_employee(self, employee_id: int):

        employee = self.db.get(
            Employee,
            employee_id
        )

        if employee is None:

            raise HTTPException(
                status_code=404,
                detail="Employee not found"
            )

        if not employee.is_active:

            raise HTTPException(
                status_code=400,
                detail="Employee is inactive"
            )

        return employee

    def get_tasks(
        self,
        employee_id=None,
        status=None,
        priority=None,
        search=None
    ):

        return self.repository.get_all(
            employee_id=employee_id,
            status=status,
            priority=priority,
            search=search
        )

    def get_task(self, task_id: int):

        task = self.repository.get_by_id(task_id)

        if task is None:

            raise HTTPException(
                status_code=404,
                detail="Task not found"
            )

        return task

    def create_task(
        self,
        data: TaskCreate,
        user_id: int
    ):

        self.validate_employee(data.employee_id)

        payload = data.model_dump()
        payload["created_by"] = user_id

        try:

            task = self.repository.create(payload)

            self.db.commit()
            self.db.refresh(task)

            return task

        except IntegrityError as exc:

            self.db.rollback()

            raise HTTPException(
                status_code=409,
                detail="Task data conflict"
            ) from exc

    def update_task(
        self,
        task_id: int,
        data: TaskUpdate
    ):

        task = self.get_task(task_id)

        self.validate_employee(data.employee_id)

        try:

            task = self.repository.update(
                task,
                data.model_dump()
            )

            self.db.commit()
            self.db.refresh(task)

            return task

        except IntegrityError as exc:

            self.db.rollback()

            raise HTTPException(
                status_code=409,
                detail="Task update conflict"
            ) from exc

    def update_status(
        self,
        task_id: int,
        data: TaskStatusUpdate
    ):

        task = self.get_task(task_id)

        try:

            task = self.repository.update(
                task,
                {"status": data.status}
            )

            self.db.commit()
            self.db.refresh(task)

            return task

        except IntegrityError as exc:

            self.db.rollback()

            raise HTTPException(
                status_code=409,
                detail="Task status update conflict"
            ) from exc

    def delete_task(self, task_id: int):

        task = self.get_task(task_id)

        try:

            self.repository.delete(task)
            self.db.commit()

        except IntegrityError as exc:

            self.db.rollback()

            raise HTTPException(
                status_code=409,
                detail="Task cannot be deleted"
            ) from exc

    def get_statistics(self):

        result = self.repository.get_statistics()

        total = result["total_tasks"]

        result["completion_percentage"] = (
            round(result["completed"] / total * 100, 2)
            if total else 0
        )

        return result
