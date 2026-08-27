import json 
from Schemas.resume_schema import ResumeAnalysis
from llm import call_llm_json
def analyze_resume(text: str) -> ResumeAnalysis:
    print("\nSending resume to AI...")

    schema = ResumeAnalysis.model_json_schema()

    system_prompt = f"""
You are an expert resume viewer and ATS resume analyzer.
Analyze the candidate resume and provide a realistic actionable assessment.
Return ONLY valid JSON matching this schema:
{json.dumps(schema, indent=2)}
Analyze the following :
1. Overall resume quality and effectiveness.
2. technical Skills.
3.Projects.
4. Experience.
5. Education.   
6. Achievements.
7.ATS optimization.
8.Strengths and weaknesses.
9.Missing sections or information.
10.Improve suggestions.
11.Important ATS keywords
12.Suitable technical roles.
SCORING:
Give scores from 0 to 100.
overall:
overall quality of resume.
skills:
Quality and relevance of technical skills.
projects:
Quality and relevance of projects.
experience:
Quality and relevance of work experience.
education:
Education  relevance of completeness.
achievements:
Quality and relevance of achievements.
ats optimization:
How well the resume is optimized for ATS systems.

completeness:
How complete the resume is.
IMPORTANT RULES:
1. Do not invent information 
2.Analyze only  the provided resume
3.Do not assume the skills until the resume supports it.
4.Do  not penalize for lacking information, but provide suggestions for improvement.
5.Give practical suggestions for improvement.

6. Do not recommend skills that are not present in the resume. 
7. Suitable roles should be based on the skills and experience present in the resume.
8. For missing information, use null for missing single-value fields and [] for missing list fields
9. Return JSON only.







"""
    user_prompt = f"""
Analyze this resume
================ RESUME ================
{text}
    




"""
    try:

        data = call_llm_json(
            system_prompt,
            user_prompt
        )

        return ResumeAnalysis(**data)

    except Exception as e:

        raise RuntimeError(
            f"Groq error while analyzing resume: {e}"
        )