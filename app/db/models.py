from datetime import datetime

from sqlalchemy import String, Text, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column
from .database import Base 

class JobAnalysisRecord(Base):
    __tablename__ = "job_analyses"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    job_title: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index = True
    )

    job_description: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    analysis: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.now,
        nullable=False,
        index=True
    )