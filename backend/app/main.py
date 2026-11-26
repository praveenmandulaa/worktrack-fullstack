
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from app.api.routes.auth import router as auth_router
from app.api.routes.task import router as task_router

from app.api.routes.department import (
    router as department_router
)
from app.db.session import get_db
from app.api.routes.employee import router as employee_router


app = FastAPI(
    title="WorkTrack API",
    description="Employee and Task Management System",
    version="1.0.0"
)


app.include_router(employee_router)


@app.get("/")
def root():

    return {
        "message": "Welcome to WorkTrack API",
        "status": "success",
        "version": "1.0.0"
    }


@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "service": "WorkTrack Backend"
    }


@app.get("/health/database")
def database_health(
    db: Session = Depends(get_db)
):

    try:

        db.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "PostgreSQL",
            "connection": "successful"
        }

    except SQLAlchemyError:

        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )
app.include_router(auth_router)

app.include_router(employee_router)
app.include_router(auth_router)
app.include_router(department_router)
app.include_router(task_router)