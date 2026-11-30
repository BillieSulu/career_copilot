import logging

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from sqlalchemy.orm import Session
from app.core.rate_limiter import limiter
from sqlalchemy import create_engine
from app.core.config import DATABASE_URL
from sqlalchemy import text
from app.db.database import engine  

from fastapi import HTTPException
from app.services.backup_service import BackupService

from app.db.database import get_db
from app.schemas.llm import (
    JobAnalysisRecordResponse,
    JobAnalysisUpdate,
    JobAnalysis,
    JobDescriptionRequest,
    PromptRequest,
)
from app.services.career_service import CareerService
from app.services.cv_service import CVService
from app.services.database_service import DatabaseService
from app.services.document_service import DocumentService
from app.services.job_service import JobService
from app.services.llm_services import LLMService
from app.services.matching_cv import MatchingService






logger = logging.getLogger(__name__)
router = APIRouter()
engine = create_engine(DATABASE_URL)
backup_service = BackupService()

def get_llm_service():
    return LLMService()


def get_document_service():
    return DocumentService()


def get_cv_service():
    return CVService()


def get_job_service():
    return JobService()


def get_matching_service():
    return MatchingService()


def get_career_service():
    return CareerService()

def get_database_service():
    return DatabaseService()


@router.get("/")
def home():
    return {
        "message": "CareerAI Copilot API is running"
    }


@router.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "CareerAI Copilot API is running"
    }

@router.get("/ready")
def readiness_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        logger.exception("Database readiness check is succesful")
        return {
            "status": "ready",
            "database": "connected"
        }

    except Exception:
        logger.exception("Database readiness check failed")
        return {
            "status": "not_ready",
            "database": "unavailable"
        }

@router.post("/generate")
def generate_response(
    request: PromptRequest,
    llm: LLMService = Depends(get_llm_service)
):
    response = llm.generate_response(
        request.prompt
    )

    return {
        "response": response
    }


@router.post("/analyze-cv")
async def analyze_cv(
    file: UploadFile = File(...),
    document_service: DocumentService = Depends(
        get_document_service
    ),
    cv_service: CVService = Depends(
        get_cv_service
    )
):

    filename, cv_text = await document_service.process_pdf(
        file
    )

    analysis = cv_service.analyze_cv(
        cv_text
    )

    return {
        "filename": filename,
        "analysis": analysis
    }


@router.post(
    "/analyze-job",
    tags=["Job Analysis"],
    summary="Analyze a job description",
    description=(
        "Extract required technical skills, soft skills, "
        "experience requirements, responsibilities, and keywords."
    ),
)
@limiter.limit("4/minute")
def analyze_job(
    request: JobDescriptionRequest,
    job_service: JobService = Depends(
        get_job_service
    ),
    database_service: DatabaseService = Depends(
        get_database_service
    ),
    db: Session = Depends(get_db)
):

    analysis = job_service.analyze_job_description(
        request.job_description
    )
    logger.info("Job analysis requested.")

    database_service.save_job_analysis(
        db=db,
        job_title=analysis.job_title,
        job_description=request.job_description,
        analysis=analysis
    )

    return analysis


@router.post("/match-cv")
async def match_cv(
    file: UploadFile = File(...),
    job_description: str = "",
    document_service: DocumentService = Depends(
        get_document_service
    ),
    matching_service: MatchingService = Depends(
        get_matching_service
    )
):

    if not job_description.strip():
        raise HTTPException(
            status_code=400,
            detail="Job description is required."
        )

    filename, cv_text = await document_service.process_pdf(
        file
    )

    match_analysis = matching_service.match_cv_to_job(
        cv_text,
        job_description
    )

    return {
        "filename": filename,
        "match_analysis": match_analysis
    }


@router.post("/cv-guidance")
async def cv_guidance(
    file: UploadFile = File(...),
    job_description: str = "",
    document_service: DocumentService = Depends(
        get_document_service
    ),
    career_service: CareerService = Depends(
        get_career_service
    )
):

    if not job_description.strip():
        raise HTTPException(
            status_code=400,
            detail="Job description is required."
        )

    filename, cv_text = await document_service.process_pdf(
        file
    )

    guidance = career_service.generate_cv_guidance(
        cv_text,
        job_description
    )

    return {
        "filename": filename,
        "guidance": guidance
    }


@router.post("/cover-letter")
async def cover_letter(
    file: UploadFile = File(...),
    job_description: str = "",
    document_service: DocumentService = Depends(
        get_document_service
    ),
    career_service: CareerService = Depends(
        get_career_service
    )
):

    if not job_description.strip():
        raise HTTPException(
            status_code=400,
            detail="Job description is required."
        )

    filename, cv_text = await document_service.process_pdf(
        file
    )

    letter = career_service.generate_cover_letter(
        cv_text,
        job_description
    )

    return {
        "filename": filename,
        "cover_letter": letter
    }


@router.post("/interview-prep")
async def interview_prep(
    file: UploadFile = File(...),
    job_description: str = "",
    document_service: DocumentService = Depends(
        get_document_service
    ),
    career_service: CareerService = Depends(
        get_career_service
    )
):

    if not job_description.strip():
        raise HTTPException(
            status_code=400,
            detail="Job description is required."
        )

    filename, cv_text = await document_service.process_pdf(
        file
    )

    questions = career_service.generate_interview_questions(
        cv_text,
        job_description
    )

    return {
        "filename": filename,
        "interview_preparation": questions
    }


@router.get(
    "/job-analyses",
    response_model=list[JobAnalysisRecordResponse],
    tags = ["Job Records"]
)
def list_job_analyses(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    job_title: str | None = Query(default=None, min_length=0, max_length=255),
    db: Session = Depends(get_db),
    database_service: DatabaseService = Depends(
        get_database_service
    ),
):
    record = database_service.list_job_analyses(
        db,
        skip=skip,
        limit=limit,
        job_title=job_title,
    )
    return record

@router.get(
    "/job-analyses/{record_id}",
    response_model=JobAnalysisRecordResponse,
    tags = ["Job Records"]
)
def get_job_analysis(
    record_id: int,
    db: Session = Depends(get_db),
    database_service: DatabaseService = Depends(
        get_database_service
    )
):
    record = database_service.get_job_analysis(
        db,
        record_id
    )

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Job analysis not found."
        )

    return record


@router.put(
    "/job-analyses/{record_id}",
    response_model=JobAnalysisUpdate,
    tags = ["Job Records"]
)
def update_job_analysis(
    record_id: int,
    request: JobAnalysisUpdate,
    db: Session = Depends(get_db),
    database_service: DatabaseService = Depends(
        get_database_service
    )
):
    record = database_service.get_job_analysis(
        db,
        record_id
    )

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Job analysis not found."
        )

    return database_service.update_job_analysis(
        db=db,
        record=record,
        job_title=request.job_title.strip(),
        job_description=request.job_description.strip()
    )


@router.delete(
        "/job-analyses/{record_id}",
        tags = ["Job Records"]
        )
def delete_job_analysis(
    record_id: int,
    db: Session = Depends(get_db),
    database_service: DatabaseService = Depends(
        get_database_service
    )
):
    record = database_service.get_job_analysis(
        db,
        record_id
    )

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Job analysis not found."
        )

    database_service.delete_job_analysis(
        db,
        record
    )

    return {
        "message": "Job analysis deleted successfully.",
        "id": record_id
    }

@router.post("/admin/backup")
def create_database_backup():
    try:
        backup_path = backup_service.create_backup()
        logger.info("Backup created successfully")
        return {
            "message": "Database backup created successfully",
            "backup_file": backup_path.name
        }

    except Exception:
        raise HTTPException(
            logger.exception("failed to create the db backup"),
            status_code=500,
            detail="Unable to create database backup"
        )