from app.services.llm_services import LLMService


class CVService:

    def __init__(self):
        self.llm = LLMService()

    def analyze_cv(self, cv_text: str) -> str:

        prompt = f"""
You are CareerAI Copilot, an AI career assistant.

Analyze the candidate's CV carefully.

Return the analysis using these sections:

1. Candidate Profile
Give a short summary of the candidate.

2. Technical Skills
List the technical skills found in the CV.

3. Education
Summarize the candidate's education.

4. Work Experience
Summarize relevant work experience.

5. Projects
List and briefly explain relevant projects.

6. Strengths
Identify specific strengths demonstrated by the CV.

7. Areas for Improvement
Identify specific areas that could be improved.

8. Missing Information
Identify important information that appears to be missing from the CV.

Do not invent information that is not present in the CV.

CV:

{cv_text}
"""

        return self.llm.generate_response(prompt)