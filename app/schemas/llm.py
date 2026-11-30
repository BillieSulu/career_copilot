from pydantic import BaseModel, ConfigDict, Field, field_validator
from datetime import datetime


class PromptRequest(BaseModel):
    prompt: str


from pydantic import BaseModel, Field, field_validator


class JobDescriptionRequest(BaseModel):
    job_description: str = Field(
        min_length=10,
        max_length=20000,
        description="The job description to analyze.",
    )

    @field_validator("job_description", mode="before")
    @classmethod
    def validate_job_description(cls, value):
        if isinstance(value, str):
            value = value.strip()
            if not value:
                raise ValueError("Job description cannot be empty.")
        return value


class JobAnalysis(BaseModel):
    job_title: str
    required_technical_skills: list[str]
    required_soft_skills: list[str]
    education_requirements: list[str]
    experience_requirements: list[str]
    responsibilities: list[str]
    preferred_skills: list[str]
    important_keywords: list[str]


class CVJobMatch(BaseModel):
    matching_skills: list[str]
    missing_technical_skills: list[str]
    matching_qualifications: list[str]
    experience_match: str
    relevant_projects: list[str]
    missing_qualifications: list[str]
    cv_improvement_recommendations: list[str]
    interview_preparation_areas: list[str]
    match_summary: str


class JobAnalysisRecordResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)
    id: int
    job_title: str
    job_description: str
    analysis: dict | None = None
    created_at: datetime


class JobAnalysisUpdate(BaseModel):
    job_title: str = Field(min_length=1, max_length=255)
    job_description: str = Field(min_length=1)

    @field_validator("job_title", "job_description")
    @classmethod
    def reject_whitespace_only(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("This field cannot be empty.")
        return value.strip()
