import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.routes import get_job_service
from app.db.database import Base, get_db
from app.main import app
from app.schemas.llm import JobAnalysis
from app.services.llm_services import LLMServiceError


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )

    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    class FakeJobService:
        def analyze_job_description(self, job_description):
            return JobAnalysis(
                job_title="Junior Python Developer",
                required_technical_skills=[
                    "Python",
                    "FastAPI",
                    "SQL",
                ],
                required_soft_skills=[
                    "Communication",
                ],
                education_requirements=[],
                experience_requirements=["0-2 years"],
                responsibilities=["Develop backend APIs"],
                preferred_skills=[],
                important_keywords=["Python", "FastAPI"],
            )

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_job_service] = FakeJobService

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()

def test_analyze_job_success(client):
    response = client.post(
        "/analyze-job",
        json={
            "job_description": (
                "Junior Python Developer. "
                "Requirements: Python, FastAPI and SQL."
            )
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["job_title"] == "Junior Python Developer"
    assert "Python" in data["required_technical_skills"]

def test_analyze_job_saves_record(client):
    client.post(
        "/analyze-job",
        json={
            "job_description": "Junior Python Developer"
        },
    )

    response = client.get("/job-analyses")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["job_title"] == (
        "Junior Python Developer" )    

def test_analyze_job_rejects_empty_description(client):
    response = client.post(
        "/analyze-job",
        json={"job_description": "   "},
    )

    assert response.status_code == 422

def test_missing_job_analysis_returns_404(client):
    response = client.get("/job-analyses/99999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Job analysis not found."

def test_gemini_failure_returns_503(client):
    class FailingJobService:
        def analyze_job_description(self, job_description):
            raise LLMServiceError(
                "The AI service is temporarily unavailable.",
                "service_unavailable"
            )

    app.dependency_overrides[get_job_service] = FailingJobService

    response = client.post(
        "/analyze-job",
        json={"job_description": "Junior Python Developer"},
    )

    assert response.status_code == 503

    response = response.json()

    assert "message" in response
    assert response['error'] == "service_unavailable"
