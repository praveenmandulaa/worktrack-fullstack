
import math

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.repositories.employee import EmployeeRepository
from app.schemas.employee import (
    EmployeeCreate,
    EmployeeUpdate
)


class EmployeeService:

    def __init__(self, db: Session):

        self.db = db
        self.repository = EmployeeRepository(db)

    def get_employee(self, employee_id: int):

        employee = self.repository.get_by_id(
            employee_id
        )

        if employee is None:
            raise HTTPException(
                status_code=404,
                detail="Employee not found"
            )

        return employee

    def get_employees(
        self,
        page: int,
        limit: int,
        search: str | None,
        department: str | None,
        sort: str,
        order: str
    ):

        employees, total = self.repository.get_all(
            page=page,
            limit=limit,
            search=search,
            department=department,
            sort=sort,
            order=order
        )

        return {
            "total": total,
            "page": page,
            "limit": limit,
            "total_pages": math.ceil(total / limit),
            "items": employees
        }

    def create_employee(self, data: EmployeeCreate):

        existing = self.repository.get_by_email(
            data.email
        )

        if existing:
            raise HTTPException(
                status_code=409,
                detail="Email already exists"
            )

        try:

            employee = self.repository.create(
                data.model_dump()
            )

            self.db.commit()
            self.db.refresh(employee)

            return employee

        except IntegrityError as exc:

            self.db.rollback()

            raise HTTPException(
                status_code=409,
                detail="Employee data conflicts with an existing record"
            ) from exc

    def update_employee(
        self,
        employee_id: int,
        data: EmployeeUpdate
    ):

        employee = self.get_employee(employee_id)

        existing = self.repository.get_by_email(
            data.email
        )

        if existing and existing.id != employee_id:

            raise HTTPException(
                status_code=409,
                detail="Email already exists"
            )

        try:

            employee = self.repository.update(
                employee,
                data.model_dump()
            )

            self.db.commit()
            self.db.refresh(employee)

            return employee

        except IntegrityError as exc:

            self.db.rollback()

            raise HTTPException(
                status_code=409,
                detail="Employee data conflicts with an existing record"
            ) from exc

    def delete_employee(self, employee_id: int):

        employee = self.get_employee(employee_id)

        try:

            self.repository.delete(employee)
            self.db.commit()

        except IntegrityError as exc:

            self.db.rollback()

            raise HTTPException(
                status_code=409,
                detail="Employee cannot be deleted"
            ) from exc

    def get_statistics(self):

        return self.repository.get_statistics()
