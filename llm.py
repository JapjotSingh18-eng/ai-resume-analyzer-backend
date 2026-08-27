from groq import Groq
from config import GROQ_API_KEY

client = Groq(
    api_key=GROQ_API_KEY
)


def call_llm_json(system_prompt: str, user_prompt: str) -> dict:

    import json
    from config import MODEL

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ],
            response_format={
                "type": "json_object"
            }
        )

    except Exception as e:
        raise RuntimeError(
            f"Groq error: {e}"
        )

    content = response.choices[0].message.content

    if not content:
        raise RuntimeError(
            "Groq returned an empty response"
        )

    try:
        return json.loads(content)

    except json.JSONDecodeError as e:
        raise RuntimeError(
            f"Invalid JSON returned by Groq: {e}"
        )