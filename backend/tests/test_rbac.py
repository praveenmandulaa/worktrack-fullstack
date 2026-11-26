
import pytest


pytestmark = [
    pytest.mark.integration,
    pytest.mark.auth
]


def test_admin_can_list_employees(
    client, admin_headers
):

    response = client.get(
        "/employees",
        headers=admin_headers
    )

    assert response.status_code == 200


def test_manager_can_list_employees(
    client, manager_headers
):

    response = client.get(
        "/employees",
        headers=manager_headers
    )

    assert response.status_code == 200


def test_employee_cannot_list_employees(
    client, employee_headers
):

    response = client.get(
        "/employees",
        headers=employee_headers
    )

    assert response.status_code == 403


def test_manager_cannot_delete_employee(
    client, manager_headers, sample_employee
):

    response = client.delete(
        f"/employees/{sample_employee['id']}",
        headers=manager_headers
    )

    assert response.status_code == 403


def test_manager_cannot_delete_task(
    client, manager_headers, sample_task
):

    response = client.delete(
        f"/tasks/{sample_task['id']}",
        headers=manager_headers
    )

    assert response.status_code == 403


def test_employee_cannot_access_tasks(
    client, employee_headers
):

    response = client.get(
        "/tasks",
        headers=employee_headers
    )

    assert response.status_code == 403


def test_unauthenticated_access(client):

    response = client.get("/employees")

    assert response.status_code == 401
