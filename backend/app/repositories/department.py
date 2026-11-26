from sqlalchemy import select, func
from app.models.employee import Employee
from sqlalchemy.orm import Session

from app.models.department import Department


class DepartmentRepository:

    def __init__(self, db: Session):

        self.db = db

    def get_all(self):

        statement = select(Department).order_by(
            Department.id.asc()
        )

        return self.db.scalars(statement).all()

    def get_by_id(self, department_id: int):

        return self.db.get(
            Department,
            department_id
        )

    def get_by_name(self, name: str):

        statement = select(Department).where(
            func.lower(Department.name) == name.lower()
        )

        return self.db.scalar(statement)

    def create(self, data: dict):

        department = Department(**data)

        self.db.add(department)
        self.db.flush()

        return department

    def update(
        self,
        department: Department,
        data: dict
    ):

        for key, value in data.items():
            setattr(department, key, value)

        self.db.flush()

        return department

    def delete(self, department: Department):

        self.db.delete(department)
        self.db.flush()

    
    
    def has_employees(self, department_name: str) -> bool:

        statement = (
            select(func.count(Employee.id))
            .where(
                func.lower(Employee.department)
                == department_name.lower()
            )
        )

        count = self.db.execute(statement).scalar_one()

        return count > 0


