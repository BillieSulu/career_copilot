from fastapi.testclient import TestClient

from app.main import app


def test_openapi_schema_returns_success():
    with TestClient(app) as client:
        response = client.get("/openapi.json")

    assert response.status_code == 200


def test_openapi_has_correct_metadata():
    with TestClient(app) as client:
        response = client.get("/openapi.json")

    schema = response.json()

    assert schema["info"]["title"] == "CareerAI Copilot API"
    assert schema["info"]["version"] == "0.1.0"


def test_openapi_includes_job_analysis_endpoint():
    with TestClient(app) as client:
        response = client.get("/openapi.json")

    schema = response.json()
    paths = schema["paths"]

    assert "/analyze-job" in paths
    assert "post" in paths["/analyze-job"]


def test_swagger_documentation_is_available():
    with TestClient(app) as client:
        response = client.get("/docs")

    assert response.status_code == 200
