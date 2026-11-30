from fastapi.testclient import TestClient

from app.api.routes import get_job_service
from app.main import app
from app.schemas.llm import JobAnalysis

client = TestClient(app)


class FakeJobService:

    def analyze_job_description(
        self,
        job_description
    ):

        return JobAnalysis(
            job_title="Junior Python Developer",
            required_technical_skills=[
                "Python",
                "FastAPI",
                "SQL"
            ],
            required_soft_skills=[
                "Communication"
            ],
            education_requirements=[],
            experience_requirements=[
                "0-2 years"
            ],
            responsibilities=[
                "Develop Python applications"
            ],
            preferred_skills=[
                "Docker"
            ],
            important_keywords=[
                "Python",
                "FastAPI",
                "SQL"
            ]
        )


def test_home():

    response = client.get("/")

    assert response.status_code == 200

    assert response.json() == {
        "message": "CareerAI Copilot API is running"
    }


def test_health():

    response = client.get("/health")

    assert response.status_code == 200

    assert response.json() == {
        "status": "healthy"
    }


def test_analyze_job():

    app.dependency_overrides[
        get_job_service
    ] = lambda: FakeJobService()

    try:

        response = client.post(
            "/analyze-job",
            json={
                "job_description": (
                    "Junior Python Developer. "
                    "Requires Python, FastAPI and SQL."
                )
            }
        )

        assert response.status_code == 200

        data = response.json()

        assert data["job_title"] == (
            "Junior Python Developer"
        )

        assert "Python" in (
            data["required_technical_skills"]
        )

    finally:

        app.dependency_overrides.clear()


def test_analyze_job_missing_field():

    response = client.post(
        "/analyze-job",
        json={}
    )

    assert response.status_code == 422