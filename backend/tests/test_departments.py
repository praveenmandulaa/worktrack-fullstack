
import pytest


pytestmark = pytest.mark.integration


def test_create_department(client, admin_headers):

    response = client.post(
        "/departments",
        headers=admin_headers,
        json={
            "name": "Engineering",
            "description": "Product Engineering",
            "is_active": True
        }
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Engineering"


def test_list_departments(
    client, admin_headers, sample_department
):

    response = client.get(
        "/departments",
        headers=admin_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_department(
    client, admin_headers, sample_department
):

    department_id = sample_department["id"]

    response = client.get(
        f"/departments/{department_id}",
        headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["name"] == "IT"


def test_update_department(
    client, admin_headers, sample_department
):

    department_id = sample_department["id"]

    response = client.put(
        f"/departments/{department_id}",
        headers=admin_headers,
        json={
            "name": "Software",
            "description": "Updated department",
            "is_active": True
        }
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Software"


def test_duplicate_department(
    client, admin_headers, sample_department
):

    response = client.post(
        "/departments",
        headers=admin_headers,
        json={
            "name": "IT",
            "description": "Duplicate department",
            "is_active": True
        }
    )

    assert response.status_code == 409


def test_department_not_found(client, admin_headers):

    response = client.get(
        "/departments/999999",
        headers=admin_headers
    )

    assert response.status_code == 404


def test_delete_department(
    client, admin_headers, sample_department
):

    department_id = sample_department["id"]

    response = client.delete(
        f"/departments/{department_id}",
        headers=admin_headers
    )

    assert response.status_code == 204

    response = client.get(
        f"/departments/{department_id}",
        headers=admin_headers
    )

    assert response.status_code == 404


def test_delete_assigned_department(
    client, admin_headers,
    sample_department, sample_employee
):

    response = client.delete(
        f"/departments/{sample_department['id']}",
        headers=admin_headers
    )

    assert response.status_code == 409
