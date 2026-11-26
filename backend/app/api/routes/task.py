
from fastapi import (
    APIRouter,
    Depends,
    Query,
    Response
)

from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User

from app.core.dependencies import require_roles

from app.services.task import TaskService

from app.schemas.task import (
    TaskCreate,
    TaskUpdate,
    TaskResponse,
    TaskStatusUpdate,
    TaskStatus,
    TaskPriority
)


router = APIRouter(
    prefix="/tasks",
    tags=["Tasks"]
)


def get_task_service(
    db: Session = Depends(get_db)
):

    return TaskService(db)


@router.get(
    "",
    response_model=list[TaskResponse],
    dependencies=[
        Depends(require_roles("admin", "manager"))
    ]
)
def get_tasks(
    employee_id: int | None = Query(None, gt=0),
    status: TaskStatus | None = None,
    priority: TaskPriority | None = None,
    search: str | None = None,
    service: TaskService = Depends(get_task_service)
):

    return service.get_tasks(
        employee_id=employee_id,
        status=status,
        priority=priority,
        search=search
    )


@router.get(
    "/stats",
    dependencies=[
        Depends(require_roles("admin", "manager"))
    ]
)
def get_task_statistics(
    service: TaskService = Depends(get_task_service)
):

    return service.get_statistics()


@router.post(
    "",
    response_model=TaskResponse,
    status_code=201
)
def create_task(
    data: TaskCreate,
    current_user: User = Depends(
        require_roles("admin", "manager")
    ),
    service: TaskService = Depends(get_task_service)
):

    return service.create_task(
        data,
        current_user.id
    )


@router.get(
    "/{task_id}",
    response_model=TaskResponse,
    dependencies=[
        Depends(require_roles("admin", "manager"))
    ]
)
def get_task(
    task_id: int,
    service: TaskService = Depends(get_task_service)
):

    return service.get_task(task_id)


@router.put(
    "/{task_id}",
    response_model=TaskResponse,
    dependencies=[
        Depends(require_roles("admin", "manager"))
    ]
)
def update_task(
    task_id: int,
    data: TaskUpdate,
    service: TaskService = Depends(get_task_service)
):

    return service.update_task(task_id, data)


@router.patch(
    "/{task_id}/status",
    response_model=TaskResponse,
    dependencies=[
        Depends(require_roles("admin", "manager"))
    ]
)
def update_task_status(
    task_id: int,
    data: TaskStatusUpdate,
    service: TaskService = Depends(get_task_service)
):

    return service.update_status(task_id, data)


@router.delete(
    "/{task_id}",
    status_code=204,
    dependencies=[
        Depends(require_roles("admin"))
    ]
)
def delete_task(
    task_id: int,
    service: TaskService = Depends(get_task_service)
):

    service.delete_task(task_id)

    return Response(status_code=204)
