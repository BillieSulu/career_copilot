import pytest
from fastapi.testclient import TestClient

from app.api.routes import get_job_service
from app.main import app
from app.schemas.llm import JobAnalysis
from app.services.llm_services import LLMServiceError

@pytest.fixture

def client():
    return TestClient(app)

class FailingJobService:

    def analyze_job_description(
        self,
        job_description: str
    ):
        raise LLMServiceError(
            "Gemini is temporarily unavailable.",
            "service_unavailable"
        )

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


def test_home(client):

    response = client.get("/")

    assert response.status_code == 200


def test_health(client):

    response = client.get("/health")

    assert response.status_code == 200



def test_analyze_job(client):
    app.dependency_overrides[get_job_service] = (
        lambda: FakeJobService()
    )

    try:
        response = client.post(
            "/analyze-job",
            json={
                "job_description": (
                    "Junior Python Developer. "
                    "Requires Python, FastAPI and SQL."
                )
            },
        )

        assert response.status_code == 200

        data = response.json()

        assert data["job_title"] == "Junior Python Developer"
        assert "Python" in data["required_technical_skills"]

    finally:
        app.dependency_overrides.pop(get_job_service, None)


def test_analyze_job_invalid_input(client):
    response = client.post(
        "/analyze-job",
        json={
            "job_title": "",
            "job_description": ""
        }
    )

    assert response.status_code == 422


def test_analyze_job_llm_failure(client):
    app.dependency_overrides[get_job_service] = (
        lambda: FailingJobService()
    )

    response = client.post(
        "/analyze-job",
        json={
            "job_description": "Python and FastAPI developer."
        }
    )

    assert response.status_code == 503

    data = response.json()

    assert data["error"] == "service_unavailable"

def test_analyze_job_missing_field(client):

    response = client.post(
        "/analyze-job",
        json={}
    )

    assert response.status_code == 422


def test_job_analyses_rejects_negative_skip(client):
    response = client.get("/job-analyses?skip=-1")

    assert response.status_code == 422


def test_job_analyses_rejects_zero_limit(client):
    response = client.get("/job-analyses?limit=0")

    assert response.status_code == 422


def test_job_analyses_rejects_limit_over_100(client):
    response = client.get("/job-analyses?limit=101")

    assert response.status_code == 422


def test_job_analyses_rejects_overlong_title(client):
    long_title = "A" * 256

    response = client.get(
        "/job-analyses",
        params={"job_title": long_title},
    )

    assert response.status_code == 422
