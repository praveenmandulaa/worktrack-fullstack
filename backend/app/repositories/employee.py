
from sqlalchemy import select, func, or_
from sqlalchemy.orm import Session

from app.models.employee import Employee


class EmployeeRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, employee_id: int):

        return self.db.get(
            Employee,
            employee_id
        )

    def get_by_email(self, email: str):

        statement = select(Employee).where(
            Employee.email == email
        )

        return self.db.scalar(statement)

    def get_all(
        self,
        page: int,
        limit: int,
        search: str | None = None,
        department: str | None = None,
        sort: str = "id",
        order: str = "asc"
    ):

        statement = select(Employee)

        if search:
            statement = statement.where(
                or_(
                    Employee.name.ilike(f"%{search}%"),
                    Employee.email.ilike(f"%{search}%"),
                    Employee.designation.ilike(
                        f"%{search}%"
                    )
                )
            )

        if department:
            statement = statement.where(
                Employee.department == department
            )

        count_statement = select(
            func.count()
        ).select_from(statement.subquery())

        total = self.db.scalar(count_statement) or 0

        allowed_columns = {
            "id": Employee.id,
            "name": Employee.name,
            "salary": Employee.salary,
            "created_at": Employee.created_at
        }

        sort_column = allowed_columns.get(
            sort,
            Employee.id
        )

        sort_expression = (
            sort_column.desc()
            if order == "desc"
            else sort_column.asc()
        )

        statement = statement.order_by(
            sort_expression,
            Employee.id.asc()
        )

        statement = statement.offset(
            (page - 1) * limit
        ).limit(limit)

        employees = self.db.scalars(
            statement
        ).all()

        return employees, total

    def create(self, data: dict):

        employee = Employee(**data)

        self.db.add(employee)
        self.db.flush()

        return employee

    def update(self, employee: Employee, data: dict):

        for key, value in data.items():
            setattr(employee, key, value)

        self.db.flush()

        return employee

    def delete(self, employee: Employee):

        self.db.delete(employee)
        self.db.flush()

    def get_statistics(self):

        statement = select(
            func.count(Employee.id).label(
                "total_employees"
            ),

            func.count(Employee.id)
            .filter(Employee.is_active.is_(True))
            .label("active_employees"),

            func.avg(Employee.salary).label(
                "average_salary"
            ),

            func.max(Employee.salary).label(
                "highest_salary"
            ),

            func.min(Employee.salary).label(
                "lowest_salary"
            )
        )

        result = self.db.execute(
            statement
        ).mappings().one()

        return dict(result)
