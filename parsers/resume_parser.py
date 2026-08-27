
import json

from pypdf import PdfReader

from Schemas.resume_schema import Resume
from llm import call_llm_json


def extract_pdf_text(
    pdf_path: str
) -> str:

    reader = PdfReader(pdf_path)

    pages = []

    for page in reader.pages:

        text = page.extract_text()

        if text:
            pages.append(text)

    text = "\n".join(pages).strip()

    if not text:

        raise ValueError(
            "Could not extract text from the PDF."
        )

    return text


def parse_resume(
    pdf_path: str
) -> Resume:

    print("\nSending resume to AI...")

    resume_text = extract_pdf_text(
        pdf_path
    )

    schema = Resume.model_json_schema()

    system_prompt = f"""
You are an expert resume parser.

Extract structured information from the resume.

Return ONLY valid JSON matching this schema:

{json.dumps(schema, indent=2)}

IMPORTANT RULES:

1. Extract ONLY information explicitly present in the resume.

2. NEVER invent skills, projects, experience,
   education or certifications.

3. Extract ALL technical skills explicitly mentioned.

4. The skills list MUST include:

   - Programming languages
   - Frameworks
   - Libraries
   - Databases
   - Cloud platforms
   - APIs
   - Developer tools
   - AI / ML technologies
   - Generative AI technologies
   - Version control tools
   - Testing tools
   - DevOps tools

5. Examples of programming languages include:
   Python, Java, C++, C#, JavaScript, TypeScript,
   Go, Rust.

6. Examples of frameworks include:
   FastAPI, Django, Flask, React, Angular,
   Spring, Spring Boot, Express.

7. Examples of databases include:
   MongoDB, MySQL, PostgreSQL, SQLite,
   Redis, Oracle.

8. Examples of tools include:
   Git, GitHub, Docker, Kubernetes, Postman.

9. Examples of cloud technologies include:
   AWS, Azure, GCP.

10. Examples of AI technologies include:
    Machine Learning, Deep Learning, Generative AI,
    LLM, RAG, LangChain, Transformers,
    OpenAI, Groq.

11. Do not combine unrelated skills into one skill.

12. Keep skills as simple names.

    Good:
    "Python"
    "FastAPI"
    "MongoDB"
    "Git"

    Bad:
    "Python developer with FastAPI experience"

13. Extract technologies mentioned inside projects
    and work experience as well.

14. Return empty lists when information is absent.

15. Return JSON only.
"""

    user_prompt = f"""
Parse the following resume.

================ RESUME ================

{resume_text}

=========================================
"""

    try:

        data = call_llm_json(
            system_prompt=system_prompt,
            user_prompt=user_prompt
        )

        resume = Resume.model_validate(
            data
        )

        return resume

    except Exception as e:

        raise RuntimeError(
            f"Error while parsing resume: {e}"
        ) from e

