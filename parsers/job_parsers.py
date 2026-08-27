
import json

from Schemas.job_schema import JobDescription
from llm import call_llm_json


def parse_job_description(
    job_description_text: str
) -> JobDescription:

    if not job_description_text.strip():
        raise ValueError(
            "Job description cannot be empty."
        )

    schema = JobDescription.model_json_schema()

    system_prompt = f"""
You are an expert job description parser.

Extract structured information from the job description.

Return ONLY valid JSON matching this schema:

{json.dumps(schema, indent=2)}

RULES:

1. Extract ONLY information explicitly present in the job description.
2. Never invent skills.
3. Never invent experience requirements.
4. Never invent responsibilities.
5. Separate required skills from preferred skills.
6. Extract technologies and tools explicitly mentioned.
7. If information is missing, use null or an empty list.
8. Return JSON only.
"""

    user_prompt = f"""
Parse this job description:

================ JOB DESCRIPTION ================

{job_description_text}

==================================================
"""

    try:

        data = call_llm_json(
            system_prompt=system_prompt,
            user_prompt=user_prompt
        )

        return JobDescription.model_validate(data)

    except Exception as e:

        raise RuntimeError(
            f"Error while parsing job description: {e}"
        ) from e

