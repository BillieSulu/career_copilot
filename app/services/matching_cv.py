from app.schemas.llm import CVJobMatch
from app.services.llm_services import LLMService


class MatchingService:

    def __init__(self):
        self.llm = LLMService()

    def match_cv_to_job(
        self,
        cv_text: str,
        job_description: str
    ) -> CVJobMatch:

        prompt = f"""
Compare the candidate's CV against the job description.

Use only information actually present in the CV and job
description.

Identify:

- Skills appearing in both
- Important technical skills required by the job but not
  demonstrated in the CV
- Matching qualifications
- How the candidate's experience relates to the role
- Relevant projects
- Missing qualifications
- Specific CV improvement recommendations
- Areas the candidate should prepare for an interview
- A concise factual summary of the match

Do not invent skills, qualifications, experience, projects,
or achievements.

CANDIDATE CV:

{cv_text}

JOB DESCRIPTION:

{job_description}
"""

        return self.llm.generate_structured_response(
            prompt,
            CVJobMatch
        )