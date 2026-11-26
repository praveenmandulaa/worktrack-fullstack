
import pytest


pytestmark = pytest.mark.integration


def test_create_employee(
    client, admin_headers, employee_payload
):

    response = client.post(
        "/employees",
        headers=admin_headers,
        json=employee_payload
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Test Employee"
    assert float(response.json()["salary"]) == 75000


def test_list_employees(
    client, admin_headers, sample_employee
):

    response = client.get(
        "/employees",
        headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert len(response.json()["items"]) == 1


def test_get_employee(
    client, admin_headers, sample_employee
):

    response = client.get(
        f"/employees/{sample_employee['id']}",
        headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["id"] == sample_employee["id"]


def test_update_employee(
    client, admin_headers,
    sample_employee, employee_payload
):

    response = client.put(
        f"/employees/{sample_employee['id']}",
        headers=admin_headers,
        json={
            **employee_payload,
            "salary": 95000,
            "designation": "Senior Developer"
        }
    )

    assert response.status_code == 200
    assert float(response.json()["salary"]) == 95000


def test_duplicate_employee_email(
    client, admin_headers,
    sample_employee, employee_payload
):

    response = client.post(
        "/employees",
        headers=admin_headers,
        json=employee_payload
    )

    assert response.status_code == 409


def test_employee_not_found(client, admin_headers):

    response = client.get(
        "/employees/999999",
        headers=admin_headers
    )

    assert response.status_code == 404


def test_search_employee(
    client, admin_headers, sample_employee
):

    response = client.get(
        "/employees?search=Test",
        headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_employee_pagination(
    client, admin_headers, sample_employee
):

    response = client.get(
        "/employees?page=1&limit=1",
        headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["page"] == 1
    assert response.json()["limit"] == 1
    assert response.json()["total_pages"] == 1



def test_filter_by_department(
    client, admin_headers,
    sample_employee, sample_department
):

    response = client.get(
        "/employees",
        headers=admin_headers,
        params={
            "department": sample_department["name"]
        }
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1

    response = client.get(
        "/employees",
        headers=admin_headers,
        params={"department": "Nonexistent"}
    )

    assert response.status_code == 200
    assert response.json()["total"] == 0



def test_invalid_department(
    client, admin_headers, employee_payload
):

    response = client.post(
        "/employees",
        headers=admin_headers,
        json={
            **employee_payload,
            "department": ""
        }
    )

    assert response.status_code == 422


def test_employee_statistics(
    client, admin_headers, sample_employee
):

    response = client.get(
        "/employees/stats",
        headers=admin_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_employees"] == 1
    assert data["active_employees"] == 1
    assert float(data["average_salary"]) == 75000


def test_delete_employee(
    client, admin_headers, sample_employee
):

    employee_id = sample_employee["id"]

    response = client.delete(
        f"/employees/{employee_id}",
        headers=admin_headers
    )

    assert response.status_code == 204

    response = client.get(
        f"/employees/{employee_id}",
        headers=admin_headers
    )

    assert response.status_code == 404


@pytest.mark.parametrize(
    "salary",
    [0, -1000, -50000]
)
def test_invalid_salary(
    client, admin_headers, employee_payload, salary
):

    response = client.post(
        "/employees",
        headers=admin_headers,
        json={
            **employee_payload,
            "salary": salary
        }
    )

    assert response.status_code == 422
