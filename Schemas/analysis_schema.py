from pydantic import BaseModel, Field


class ResumeScore(BaseModel):

    overall: float

    skills: float

    projects: float

    experience: float

    education: float

    achievements: float

    ats_optimization: float

    completeness: float


class ResumeAnalysis(BaseModel):

    score: ResumeScore

    strengths: list[str] = Field(
        default_factory=list
    )

    weaknesses: list[str] = Field(
        default_factory=list
    )

    sections_present: list[str] = Field(
        default_factory=list
    )

    missing_sections: list[str] = Field(
        default_factory=list
    )

    improvement_suggestions: list[str] = Field(
        default_factory=list
    )

    ats_keywords: list[str] = Field(
        default_factory=list
    )

    suitable_roles: dict[str, float] = Field(
        default_factory=dict
    )

    role_reasoning: dict[str, str] = Field(
        default_factory=dict
    )