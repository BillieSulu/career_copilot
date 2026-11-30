from app.schemas.llm import JobAnalysis
from app.services.llm_services import LLMService


class JobService:

    def __init__(self):
        self.llm = LLMService()

    def analyze_job_description(
        self,
        job_description: str,
    ) -> JobAnalysis:

        prompt = f"""
Analyze the following job description.

Extract only information that is explicitly present.

Identify:

- Job title
- Required technical skills
- Required soft skills
- Education requirements
- Experience requirements
- Main responsibilities
- Preferred skills
- Important keywords

Do not invent information.

JOB DESCRIPTION:

{job_description}
"""

        return self.llm.generate_structured_response(
            prompt,
            JobAnalysis
        )