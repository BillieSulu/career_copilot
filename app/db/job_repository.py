import logging

from sqlalchemy.orm import Session

from app.db.models import JobAnalysisRecord

logger = logging.getLogger(__name__)

class DatabaseServiceError(Exception):
    '''Catches any error occuring during a database action'''

class JobRepository:

    def create(
        self,
        db: Session,
        job_title: str,
        job_description: str,
        analysis: str
    ) -> JobAnalysisRecord:

        record = JobAnalysisRecord(
            job_title=job_title,
            job_description=job_description,
            analysis=analysis
        )

        try:
            db.add(record)
            db.commit()
            db.refresh(record)
            return record

        except Exception as exc:
            db.rollback()
            logger.exception("Failed to save record")
            raise DatabaseServiceError(
                "Unable to save job analysis"
            ) from exc
            
    def get_by_id(
        self,
        db: Session,
        record_id: int
    ) -> JobAnalysisRecord | None:

        return db.get(JobAnalysisRecord, record_id)
 
    def get_all(
       self,
       db: Session,
       skip: int = 0,
       limit: int = 20,
       job_title: str | None = None,
    ) -> list[JobAnalysisRecord]:
    
        query = db.query(JobAnalysisRecord)

        if job_title and job_title.strip():
            query = query.filter(
            JobAnalysisRecord.job_title.ilike(
                f"%{job_title.strip()}%"
            )
        )

        return (
           query.order_by(JobAnalysisRecord.id.desc())
           .offset(skip)
           .limit(limit)
           .all()
    )


    def update(
        self,
        db: Session,
        record: JobAnalysisRecord,
        job_title: str,
        job_description: str
    ) -> JobAnalysisRecord:

        try:
            record.job_title = job_title
            record.job_description = job_description

            db.commit()
            db.refresh(record)

            return record

        except Exception:
            db.rollback()
            logger.exception("Failed to update record")
            raise

    def delete(
        self,
        db: Session,
        record: JobAnalysisRecord
    ) -> None:

        try:
            db.delete(record)
            db.commit()

        except Exception:
            db.rollback()
            logger.exception("Failed to delete record")
            raise
