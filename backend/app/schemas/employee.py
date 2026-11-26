
from datetime import datetime
from decimal import Decimal

from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    ConfigDict
)


class EmployeeBase(BaseModel):

    name: str = Field(
        min_length=2,
        max_length=100
    )

    email: EmailStr = Field(max_length=255)

    department: str = Field(
        min_length=2,
        max_length=100
    )

    designation: str = Field(
        min_length=2,
        max_length=100
    )

    salary: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2
    )

    is_active: bool = True


class EmployeeCreate(EmployeeBase):
    pass


class EmployeeUpdate(EmployeeBase):
    pass


class EmployeeResponse(EmployeeBase):

    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


class EmployeeListResponse(BaseModel):

    total: int
    page: int
    limit: int
    total_pages: int
    items: list[EmployeeResponse]
