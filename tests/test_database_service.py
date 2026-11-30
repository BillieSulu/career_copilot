import json

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.database import Base
from app.services.database_service import DatabaseService


@pytest.fixture
def db_session():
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

    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture
def database_service():
    return DatabaseService()


def test_save_job_analysis(db_session, database_service):
    analysis = {
        "job_title": "Junior Python Developer",
        "required_technical_skills": ["Python", "FastAPI"],
        "required_soft_skills": ["Communication"],
    }

    record = database_service.save_job_analysis(
        db=db_session,
        job_title="Junior Python Developer",
        job_description="Python and FastAPI developer",
        analysis=analysis,
    )

    assert record.id is not None
    assert record.job_title == "Junior Python Developer"
    assert record.job_description == "Python and FastAPI developer"
    assert json.loads(record.analysis) == analysis


def test_get_job_analysis(db_session, database_service):
    record = database_service.save_job_analysis(
        db=db_session,
        job_title="Python Developer",
        job_description="Build APIs",
        analysis={"job_title": "Python Developer"},
    )

    retrieved = database_service.get_job_analysis(
        db_session,
        record.id,
    )

    assert retrieved is not None
    assert retrieved.id == record.id


def test_get_nonexistent_job_analysis(db_session, database_service):
    result = database_service.get_job_analysis(
        db_session,
        99999,
    )

    assert result is None


def test_list_job_analyses(db_session, database_service):
    database_service.save_job_analysis(
        db_session,
        "Python Developer",
        "Build APIs",
        {"job_title": "Python Developer"},
    )

    database_service.save_job_analysis(
        db_session,
        "Backend Developer",
        "Maintain backend services",
        {"job_title": "Backend Developer"},
    )

    records = database_service.list_job_analyses(db_session)

    assert len(records) == 2


def test_update_job_analysis(db_session, database_service):
    record = database_service.save_job_analysis(
        db_session,
        "Python Developer",
        "Build APIs",
        {"job_title": "Python Developer"},
    )

    updated = database_service.update_job_analysis(
        db=db_session,
        record=record,
        job_title="Junior Backend Developer",
        job_description="Build and maintain REST APIs",
    )

    assert updated.job_title == "Junior Backend Developer"
    assert updated.job_description == "Build and maintain REST APIs"


def test_delete_job_analysis(db_session, database_service):
    record = database_service.save_job_analysis(
        db_session,
        "Python Developer",
        "Build APIs",
        {"job_title": "Python Developer"},
    )

    record_id = record.id

    database_service.delete_job_analysis(db_session, record)

    result = database_service.get_job_analysis(
        db_session,
        record_id,
    )

    assert result is None

def test_list_job_analyses_filters_by_title(db_session):
    service = DatabaseService()

    service.save_job_analysis(
        db_session,
        job_title="Junior Python Developer",
        job_description="Python and FastAPI",
        analysis={"job_title": "Junior Python Developer"},
    )

    service.save_job_analysis(
        db_session,
        job_title="Data Analyst",
        job_description="SQL and reporting",
        analysis={"job_title": "Data Analyst"},
    )

    results = service.list_job_analyses(
        db_session,
        job_title="python",
    )

    assert len(results) == 1
    assert results[0].job_title == "Junior Python Developer"

def test_list_job_analyses_pagination(db_session):
    service = DatabaseService()

    for i in range(5):
        service.save_job_analysis(
            db_session,
            job_title=f"Developer {i}",
            job_description=f"Description {i}",
            analysis={"job_title": f"Developer {i}"},
        )

    results = service.list_job_analyses(
        db_session,
        skip=1,
        limit=2,
    )

    assert len(results) == 2
    assert results[0].job_title == "Developer 3"
    assert results[1].job_title == "Developer 2"