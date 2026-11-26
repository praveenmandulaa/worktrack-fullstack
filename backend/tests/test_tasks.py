
import pytest


pytestmark = pytest.mark.integration


def test_create_task(
    client, admin_headers, task_payload
):

    response = client.post(
        "/tasks",
        headers=admin_headers,
        json=task_payload
    )

    assert response.status_code == 201
    assert response.json()["status"] == "pending"
    assert response.json()["employee_id"] == task_payload["employee_id"]


def test_list_tasks(
    client, admin_headers, sample_task
):

    response = client.get(
        "/tasks",
        headers=admin_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_task(
    client, admin_headers, sample_task
):

    response = client.get(
        f"/tasks/{sample_task['id']}",
        headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["id"] == sample_task["id"]


def test_update_task(
    client, admin_headers,
    sample_task, task_payload
):

    response = client.put(
        f"/tasks/{sample_task['id']}",
        headers=admin_headers,
        json={
            **task_payload,
            "title": "Updated REST API task",
            "priority": "medium"
        }
    )

    assert response.status_code == 200
    assert response.json()["priority"] == "medium"


def test_update_task_status(
    client, admin_headers, sample_task
):

    response = client.patch(
        f"/tasks/{sample_task['id']}/status",
        headers=admin_headers,
        json={"status": "completed"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "completed"


def test_task_statistics(
    client, admin_headers, sample_task
):

    response = client.get(
        "/tasks/stats",
        headers=admin_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_tasks"] == 1
    assert data["pending"] == 1
    assert data["completed"] == 0
    assert data["completion_percentage"] == 0


def test_filter_tasks_by_status(
    client, admin_headers, sample_task
):

    response = client.get(
        "/tasks?status=pending",
        headers=admin_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_invalid_employee_assignment(
    client, admin_headers, task_payload
):

    response = client.post(
        "/tasks",
        headers=admin_headers,
        json={
            **task_payload,
            "employee_id": 999999
        }
    )

    assert response.status_code == 404


def test_invalid_task_status(
    client, admin_headers, task_payload
):

    response = client.post(
        "/tasks",
        headers=admin_headers,
        json={
            **task_payload,
            "status": "invalid_status"
        }
    )

    assert response.status_code == 422


def test_invalid_task_priority(
    client, admin_headers, task_payload
):

    response = client.post(
        "/tasks",
        headers=admin_headers,
        json={
            **task_payload,
            "priority": "urgent"
        }
    )

    assert response.status_code == 422


def test_delete_task(
    client, admin_headers, sample_task
):

    task_id = sample_task["id"]

    response = client.delete(
        f"/tasks/{task_id}",
        headers=admin_headers
    )

    assert response.status_code == 204

    response = client.get(
        f"/tasks/{task_id}",
        headers=admin_headers
    )

    assert response.status_code == 404


def test_delete_employee_with_tasks(
    client, admin_headers,
    sample_employee, sample_task
):

    response = client.delete(
        f"/employees/{sample_employee['id']}",
        headers=admin_headers
    )

    assert response.status_code == 409
