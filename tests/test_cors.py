
from fastapi.testclient import TestClient

from app.main import app


def test_allowed_origin_receives_cors_headers():
    with TestClient(app) as client:
        response = client.options(
            "/analyze-job",
            headers={
                "Origin": "http://localhost:3000",
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "content-type",
            },
        )

    assert response.status_code == 200
    assert (
        response.headers["access-control-allow-origin"]
        == "http://localhost:3000"
    )
    assert "POST" in response.headers["access-control-allow-methods"]


def test_unapproved_origin_is_not_allowed():
    with TestClient(app) as client:
        response = client.options(
            "/analyze-job",
            headers={
                "Origin": "http://unapproved.example",
                "Access-Control-Request-Method": "POST",
            },
        )

    assert "access-control-allow-origin" not in response.headers
