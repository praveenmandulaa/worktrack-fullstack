
from fastapi import (
    APIRouter,
    Depends,
    Response,
    status
)

from sqlalchemy.orm import Session

from app.db.session import get_db

from app.core.dependencies import require_roles

from app.services.department import (
    DepartmentService
)

from app.schemas.department import (
    DepartmentCreate,
    DepartmentUpdate,
    DepartmentResponse
)


router = APIRouter(
    prefix="/departments",
    tags=["Departments"]
)


def get_department_service(
    db: Session = Depends(get_db)
):

    return DepartmentService(db)


@router.get(
    "",
    response_model=list[DepartmentResponse],
    dependencies=[
        Depends(require_roles("admin", "manager"))
    ]
)
def get_departments(
    service: DepartmentService = Depends(
        get_department_service
    )
):

    return service.get_departments()


@router.get(
    "/{department_id}",
    response_model=DepartmentResponse,
    dependencies=[
        Depends(require_roles("admin", "manager"))
    ]
)
def get_department(
    department_id: int,
    service: DepartmentService = Depends(
        get_department_service
    )
):

    return service.get_department(department_id)


@router.post(
    "",
    response_model=DepartmentResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[
        Depends(require_roles("admin"))
    ]
)
def create_department(
    data: DepartmentCreate,
    service: DepartmentService = Depends(
        get_department_service
    )
):

    return service.create_department(data)


@router.put(
    "/{department_id}",
    response_model=DepartmentResponse,
    dependencies=[
        Depends(require_roles("admin"))
    ]
)
def update_department(
    department_id: int,
    data: DepartmentUpdate,
    service: DepartmentService = Depends(
        get_department_service
    )
):

    return service.update_department(
        department_id,
        data
    )


@router.delete(
    "/{department_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[
        Depends(require_roles("admin"))
    ]
)
def delete_department(
    department_id: int,
    service: DepartmentService = Depends(
        get_department_service
    )
):

    service.delete_department(department_id)

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )
