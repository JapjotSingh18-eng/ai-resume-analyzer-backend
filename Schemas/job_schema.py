
from pydantic import BaseModel, Field


class JobDescription(BaseModel):

    job_title: str | None = None

    required_skills: list[str] = Field(
        default_factory=list
    )

    preferred_skills: list[str] = Field(
        default_factory=list
    )

    responsibilities: list[str] = Field(
        default_factory=list
    )

    experience: str | None = None

    education: str | None = None

    tools_and_technologies: list[str] = Field(
        default_factory=list
    )

