
import pytest


@pytest.mark.integration
def test_root(client):

    response = client.get("/")

    assert response.status_code == 200
    assert isinstance(response.json(), dict)


@pytest.mark.integration
def test_health(client):

    response = client.get("/health")

    assert response.status_code == 200


@pytest.mark.integration
def test_database_health(client):

    response = client.get("/health/database")

    assert response.status_code == 200


@pytest.mark.integration
def test_invalid_endpoint(client):

    response = client.get("/invalid-endpoint")

    assert response.status_code == 404
