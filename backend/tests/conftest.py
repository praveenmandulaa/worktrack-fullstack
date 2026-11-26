
import os

import pytest

# Configure the test environment BEFORE importing the app.
os.environ["ENV_FILE"] = ".env.test"

from fastapi.testclient import TestClient
from sqlalchemy import text

from app.core.config import settings
from app.db.session import engine, SessionLocal, get_db
from app.main import app


def verify_test_database():

    if settings.APP_ENV != "testing":
        raise RuntimeError("Invalid testing environment")

    if settings.DB_NAME != "worktrack_test_db":
        raise RuntimeError("Unsafe database configuration")

    with engine.connect() as connection:

        database_name = connection.execute(
            text("SELECT current_database()")
        ).scalar_one()

        if database_name != "worktrack_test_db":
            raise RuntimeError(
                "Tests must use worktrack_test_db"
            )


@pytest.fixture(scope="session", autouse=True)
def check_database():

    verify_test_database()


def clean_database():

    verify_test_database()

    with engine.begin() as connection:

        connection.execute(
            text("""
                TRUNCATE TABLE
                    tasks,
                    employees,
                    departments,
                    users
                RESTART IDENTITY
            """)
        )


@pytest.fixture
def db():

    clean_database()

    session = SessionLocal()

    try:

        yield session

    finally:

        session.close()
        clean_database()


@pytest.fixture
def client(db):

    def override_get_db():

        yield db

    app.dependency_overrides[get_db] = override_get_db

    try:

        with TestClient(app) as test_client:

            yield test_client

    finally:

        app.dependency_overrides.pop(get_db, None)

from app.models.user import User
from app.core.security import hash_password


@pytest.fixture
def user_factory(db):

    def create_user(role="employee", is_active=True):

        user = User(
            name=f"Test {role}",
            email=f"{role}@example.com",
            password_hash=hash_password("TestPassword@123"),
            role=role,
            is_active=is_active
        )

        db.add(user)
        db.commit()
        db.refresh(user)

        return user

    return create_user


@pytest.fixture
def auth_headers_factory(client, user_factory):

    def create_headers(role="employee"):

        user = user_factory(role=role)

        response = client.post(
            "/auth/login",
            data={
                "username": user.email,
                "password": "TestPassword@123"
            }
        )

        assert response.status_code == 200, response.text

        token = response.json()["access_token"]

        return {
            "Authorization": f"Bearer {token}"
        }

    return create_headers


@pytest.fixture
def admin_headers(auth_headers_factory):

    return auth_headers_factory("admin")


@pytest.fixture
def manager_headers(auth_headers_factory):

    return auth_headers_factory("manager")


@pytest.fixture
def employee_headers(auth_headers_factory):

    return auth_headers_factory("employee")


@pytest.fixture
def sample_department(client, admin_headers):

    response = client.post(
        "/departments",
        headers=admin_headers,
        json={
            "name": "IT",
            "description": "Software Development",
            "is_active": True
        }
    )

    assert response.status_code == 201, response.text

    return response.json()



@pytest.fixture
def employee_payload(sample_department):

    return {
        "name": "Test Employee",
        "email": "testemployee@example.com",
        "department": sample_department["name"],
        "designation": "Python Developer",
        "salary": 75000,
        "is_active": True
    }



@pytest.fixture
def sample_employee(client, admin_headers, employee_payload):

    response = client.post(
        "/employees",
        headers=admin_headers,
        json=employee_payload
    )

    assert response.status_code == 201, response.text

    return response.json()


@pytest.fixture
def task_payload(sample_employee):

    return {
        "title": "Develop REST APIs",
        "description": "Build FastAPI endpoints",
        "employee_id": sample_employee["id"],
        "status": "pending",
        "priority": "high",
        "due_date": None
    }


@pytest.fixture
def sample_task(client, admin_headers, task_payload):

    response = client.post(
        "/tasks",
        headers=admin_headers,
        json=task_payload
    )

    assert response.status_code == 201, response.text

    return response.json()
