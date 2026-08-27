
import json

from Schemas.resume_schema import Resume
from Schemas.job_schema import JobDescription
from Schemas.interview_schema import InterviewQuestions

from llm import call_llm_json


def generate_questions(
    resume: Resume,
    job: JobDescription | None = None
) -> InterviewQuestions:

    print("\nGenerating interview questions...")

    schema = InterviewQuestions.model_json_schema()

    resume_data = resume.model_dump_json(
        indent=2
    )

    if job:

        job_data = job.model_dump_json(
            indent=2
        )

    else:

        job_data = "No job description provided."

    system_prompt = f"""
You are an expert technical interviewer.

Your task is to generate interview questions
for a candidate.

CANDIDATE RESUME:

{resume_data}

JOB DESCRIPTION:

{job_data}

Return ONLY valid JSON matching this schema:

{json.dumps(schema, indent=2)}

IMPORTANT RULES:

1. The resume is the source of truth about
   what the candidate knows.

2. NEVER assume the candidate knows a technology
   only because it appears in the job description.

3. Ask technical questions primarily about
   technologies explicitly present in the resume.

4. If a technology is required by the job but
   missing from the resume, you may ask a
   learning/adaptation question about it.

5. Do not claim that the candidate has experience
   with a technology that is not in the resume.

6. Include questions about the candidate's
   actual projects.

7. Include questions about actual experience.

8. Include programming questions related to
   languages in the resume.

9. Include database questions only when databases
   are present in the resume.

10. Include API questions when API-related
    technologies are present in the resume.

11. Include AI/ML questions when AI/ML technologies
    are present in the resume.

12. Include easy, medium and hard questions.

13. Include follow-up questions.

14. When a job description is provided, include
    a small number of job-specific questions.

15. Do not generate answers.

16. Return JSON only.
"""

    user_prompt = f"""
Generate personalized interview questions.

Resume:

{resume_data}

Job Description:

{job_data}
"""

    try:

        data = call_llm_json(
            system_prompt=system_prompt,
            user_prompt=user_prompt
        )

        return InterviewQuestions.model_validate(
            data
        )

    except Exception as e:

        raise RuntimeError(
            f"LLM error while generating interview questions: {e}"
        ) from e

