import json
from typing import Any
from sqlalchemy.orm import Session

from app.db.job_repository import JobRepository
from app.db.models import JobAnalysisRecord


class DatabaseService:
    def __init__(self):
        self.repository = JobRepository()

    def save_job_analysis(
        self,
        db: Session,
        job_title: str,
        job_description: str,
        analysis: Any
    ) -> JobAnalysisRecord:

        if hasattr(analysis, "model_dump"):
            analysis_data = analysis.model_dump()
        else:
            analysis_data = analysis

        if not isinstance(analysis_data, dict):
            raise ValueError("Analysis must be a dictionary or Pydantic model.")

        analysis_json = json.dumps(analysis_data)

        return self.repository.create(
        db=db,
        job_title=job_title,
        job_description=job_description,
        analysis=analysis_json
    )

    def get_job_analysis(
       self,
       db: Session,
       record_id: int
       ) -> dict | None:

        record = self.repository.get_by_id(
           db=db,
           record_id=record_id
        )

        if record is None:
           return None

        analysis_data = (
           json.loads(record.analysis)
           if record.analysis
           else None
        )

        return {
           "id": record.id,
           "job_title": record.job_title,
           "job_description": record.job_description,
           "analysis": analysis_data,
           "created_at": record.created_at
    }

    # Retrieve multiple analyses
    def list_job_analyses(
       self,
       db: Session,
       skip: int = 0,
       limit: int = 20,
       job_title: str | None = None,
    ) -> list[dict]:

       records = self.repository.get_all(
          db,
          skip=skip,
          limit=limit,
          job_title=job_title,
        )

       results = []

       for record in records:
            analysis_data = (
            json.loads(record.analysis)
            if record.analysis
            else None
        )

            results.append({
                "id": record.id,
                "job_title": record.job_title,
                "job_description": record.job_description,
                "analysis": analysis_data,
                "created_at": record.created_at
        })

       return results

    # Update an existing analysis record
    def update_job_analysis(
        self,
        db: Session,
        record: JobAnalysisRecord,
        job_title: str,
        job_description: str
    ) -> JobAnalysisRecord:
        return self.repository.update(
            db,
            record,
            job_title,
            job_description
        )

    # Delete an analysis record
    def delete_job_analysis(
        self,
        db: Session,
        record: JobAnalysisRecord
    ) -> None:
        self.repository.delete(db, record)