from fastapi.testclient import TestClient

from app.main import app


def test_api_documentation_is_available():
    with TestClient(app) as client:
        response = client.get("/openapi.json")

    assert response.status_code == 200

    schema = response.json()
    assert "/analyze-job" in schema["paths"]


def test_analyze_job_rejects_empty_description():
    with TestClient(app) as client:
        response = client.post(
            "/analyze-job",
            json={"job_description": ""},
        )

    assert response.status_code == 422


def test_health_endpoint_is_available():
    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
