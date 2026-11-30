from app.services.llm_services import LLMService


class CareerService:

    def __init__(self):
        self.llm = LLMService()

    def generate_cv_guidance(
        self,
        cv_text: str,
        job_description: str
    ) -> str:

        prompt = f"""
You are CareerAI Copilot, an AI career assistant.

Help the candidate tailor their CV for the job description.

Analyze the CV against the job description and provide:

1. Profile Summary
Suggest how the candidate's professional summary could be
tailored to this particular role.

2. Skills to Highlight
Identify skills already present in the CV that should receive
more emphasis.

3. Skills to Add Carefully
Identify job requirements that the candidate appears to have
evidence for but does not clearly mention in their CV.

4. Experience Improvements
Suggest ways to describe existing experience more clearly
for this role.

5. Project Improvements
Identify projects that should be emphasized and explain why.

6. Keywords
List relevant keywords from the job description that are
supported by the candidate's CV.

7. Missing Requirements
List important requirements that are not demonstrated in
the CV.

8. Action Plan
Give a short list of concrete changes the candidate should
make before applying.

Do not invent experience, skills, qualifications, projects,
achievements, or technologies.

CANDIDATE CV:

{cv_text}

JOB DESCRIPTION:

{job_description}
"""

        return self.llm.generate_response(prompt)

    def generate_cover_letter(
        self,
        cv_text: str,
        job_description: str
    ) -> str:

        prompt = f"""
You are CareerAI Copilot, an AI career assistant.

Write a professional cover letter for the candidate based
only on information contained in the CV.

The cover letter should:

- Be tailored to the job description.
- Clearly connect relevant skills and experience to the role.
- Mention relevant projects when useful.
- Sound natural and professional.
- Avoid generic exaggerated claims.
- Avoid inventing experience or qualifications.
- Be approximately 300-400 words.
- Use placeholders where personal information is missing.

Return only the cover letter.

CANDIDATE CV:

{cv_text}

JOB DESCRIPTION:

{job_description}
"""

        return self.llm.generate_response(prompt)

    def generate_interview_questions(
        self,
        cv_text: str,
        job_description: str
    ) -> str:

        prompt = f"""
You are CareerAI Copilot, an AI interview preparation assistant.

Generate interview questions based on the candidate's CV
and the job description.

Organize the questions into:

1. General Questions
5 questions.

2. Technical Questions
5 questions related to the technologies and skills required
by the job.

3. CV-Based Questions
5 questions about projects, education, skills, and experience
mentioned in the CV.

4. Behavioral Questions
5 questions relevant to the responsibilities of the role.

5. Preparation Areas
List the most important technical or professional topics
the candidate should review.

Do not invent information about the candidate.

CANDIDATE CV:

{cv_text}

JOB DESCRIPTION:

{job_description}
"""

        return self.llm.generate_response(prompt)