
from typing import Literal

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session
from fastapi import Depends
from app.core.dependencies import require_roles

from app.db.session import get_db
from app.schemas.employee import (
    EmployeeCreate,
    EmployeeUpdate,
    EmployeeResponse,
    EmployeeListResponse
)
from app.services.employee import EmployeeService


router = APIRouter(
    prefix="/employees",
    tags=["Employees"]
)


def get_employee_service(
    db: Session = Depends(get_db)
):

    return EmployeeService(db)


@router.post(
    "",
    response_model=EmployeeResponse,
    status_code=201,
    dependencies=[
        Depends(require_roles("admin", "manager"))
    ]
)

def create_employee(
    data: EmployeeCreate,
    service: EmployeeService = Depends(
        get_employee_service
    )
):

    return service.create_employee(data)


@router.get(
    "",
    response_model=EmployeeListResponse,
    dependencies=[
        Depends(require_roles("admin", "manager"))
    ]
)

def get_employees(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    search: str | None = Query(default=None),
    department: str | None = Query(default=None),
    sort: Literal[
        "id", "name", "salary", "created_at"
    ] = "id",
    order: Literal["asc", "desc"] = "asc",
    service: EmployeeService = Depends(
        get_employee_service
    )
):

    return service.get_employees(
        page,
        limit,
        search,
        department,
        sort,
        order
    )

@router.get("/stats")
def get_employee_statistics(
    service: EmployeeService = Depends(
        get_employee_service
    )
):
    return service.get_statistics()
@router.get(
    "/{employee_id}",
    response_model=EmployeeResponse
)
def get_employee(
    employee_id: int,
    service: EmployeeService = Depends(
        get_employee_service
    )
):

    return service.get_employee(employee_id)


@router.put(
    "/{employee_id}",
    response_model=EmployeeResponse,
    dependencies=[
        Depends(require_roles("admin", "manager"))
    ]
)
def update_employee(
    employee_id: int,
    data: EmployeeUpdate,
    service: EmployeeService = Depends(
        get_employee_service
    )
):

    return service.update_employee(
        employee_id,
        data
    )


@router.delete(
    "/{employee_id}",
    status_code=204,
    dependencies=[
        Depends(require_roles("admin"))
    ]
)
def delete_employee(
    employee_id: int,
    service: EmployeeService = Depends(
        get_employee_service
    )
):

    service.delete_employee(employee_id)

    return Response(status_code=204)
