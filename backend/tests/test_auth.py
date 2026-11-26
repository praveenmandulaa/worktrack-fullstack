
import pytest


pytestmark = [
    pytest.mark.integration,
    pytest.mark.auth
]


REGISTER_DATA = {
    "name": "Test User",
    "email": "newuser@example.com",
    "password": "TestPassword@123"
}


def test_register_user(client):

    response = client.post(
        "/auth/register",
        json=REGISTER_DATA
    )

    assert response.status_code == 201

    data = response.json()

    assert data["email"] == REGISTER_DATA["email"]
    assert data["role"] == "employee"
    assert data["is_active"] is True
    assert "password_hash" not in data


def test_duplicate_registration(client):

    client.post("/auth/register", json=REGISTER_DATA)

    response = client.post(
        "/auth/register",
        json=REGISTER_DATA
    )

    assert response.status_code == 409


def test_invalid_email(client):

    response = client.post(
        "/auth/register",
        json={
            **REGISTER_DATA,
            "email": "invalid-email"
        }
    )

    assert response.status_code == 422


def test_short_password(client):

    response = client.post(
        "/auth/register",
        json={
            **REGISTER_DATA,
            "password": "123"
        }
    )

    assert response.status_code == 422


def test_login_success(client, user_factory):

    user = user_factory("admin")

    response = client.post(
        "/auth/login",
        data={
            "username": user.email,
            "password": "TestPassword@123"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


def test_login_wrong_password(client, user_factory):

    user = user_factory("admin")

    response = client.post(
        "/auth/login",
        data={
            "username": user.email,
            "password": "WrongPassword"
        }
    )

    assert response.status_code == 401


def test_login_unknown_user(client):

    response = client.post(
        "/auth/login",
        data={
            "username": "unknown@example.com",
            "password": "TestPassword@123"
        }
    )

    assert response.status_code == 401


def test_inactive_user_login(client, user_factory):

    user = user_factory("employee", is_active=False)

    response = client.post(
        "/auth/login",
        data={
            "username": user.email,
            "password": "TestPassword@123"
        }
    )

    assert response.status_code == 403


def test_get_current_user(client, admin_headers):

    response = client.get(
        "/auth/me",
        headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["role"] == "admin"


def test_profile_without_token(client):

    response = client.get("/auth/me")

    assert response.status_code == 401


def test_profile_invalid_token(client):

    response = client.get(
        "/auth/me",
        headers={
            "Authorization": "Bearer invalid-token"
        }
    )

    assert response.status_code == 401


def test_registration_cannot_escalate_role(client):

    response = client.post(
        "/auth/register",
        json={
            **REGISTER_DATA,
            "role": "admin"
        }
    )

    assert response.status_code == 201
    assert response.json()["role"] == "employee"
