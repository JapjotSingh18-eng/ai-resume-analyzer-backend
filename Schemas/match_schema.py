
from pydantic import BaseModel, Field


class JobMatch(BaseModel):

    match_score: float = Field(
        ge=0,
        le=100
    )

    matching_skills: list[str] = Field(
        default_factory=list
    )

    missing_required_skills: list[str] = Field(
        default_factory=list
    )

    missing_preferred_skills: list[str] = Field(
        default_factory=list
    )

    recommendation: str

