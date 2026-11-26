from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.repositories.department import (
    DepartmentRepository
)

from app.schemas.department import (
    DepartmentCreate,
    DepartmentUpdate
)


class DepartmentService:

    def __init__(self, db: Session):

        self.db = db
        self.repository = DepartmentRepository(db)

    def get_departments(self):

        return self.repository.get_all()

    def get_department(self, department_id: int):

        department = self.repository.get_by_id(
            department_id
        )

        if department is None:

            raise HTTPException(
                status_code=404,
                detail="Department not found"
            )

        return department

    def create_department(
        self,
        data: DepartmentCreate
    ):

        existing = self.repository.get_by_name(
            data.name
        )

        if existing:

            raise HTTPException(
                status_code=409,
                detail="Department already exists"
            )

        try:

            department = self.repository.create(
                data.model_dump()
            )

            self.db.commit()
            self.db.refresh(department)

            return department

        except IntegrityError as exc:

            self.db.rollback()

            raise HTTPException(
                status_code=409,
                detail="Department data conflict"
            ) from exc

    def update_department(
        self,
        department_id: int,
        data: DepartmentUpdate
    ):

        department = self.get_department(
            department_id
        )

        existing = self.repository.get_by_name(
            data.name
        )

        if existing and existing.id != department_id:

            raise HTTPException(
                status_code=409,
                detail="Department already exists"
            )

        try:

            department = self.repository.update(
                department,
                data.model_dump()
            )

            self.db.commit()
            self.db.refresh(department)

            return department

        except IntegrityError as exc:

            self.db.rollback()

            raise HTTPException(
                status_code=409,
                detail="Department data conflict"
            ) from exc

  
    def delete_department(self, department_id: int):

        department = self.get_department(department_id)

        if self.repository.has_employees(department.name):

            raise HTTPException(
                status_code=409,
                detail=(
                    "Cannot delete department with "
                    "assigned employees"
                )
            )

        try:

            self.repository.delete(department)
            self.db.commit()

        except IntegrityError:

            self.db.rollback()

            raise HTTPException(
                status_code=409,
                detail="Department is currently in use"
            )

