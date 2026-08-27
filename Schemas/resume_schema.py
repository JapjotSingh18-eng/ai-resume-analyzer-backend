
from pydantic import BaseModel, Field


class Project(BaseModel):
    name: str = ""
    description: str = ""
    technologies: list[str] = Field(
        default_factory=list
    )


class Experience(BaseModel):
    company: str = ""
    role: str = ""
    description: str = ""
    technologies: list[str] = Field(
        default_factory=list
    )


class Education(BaseModel):
    degree: str = ""
    institution: str = ""
    year: str = ""


class Resume(BaseModel):

    name: str = ""

    email: str = ""

    phone: str = ""

    location: str = ""

    summary: str = ""

    skills: list[str] = Field(
        default_factory=list
    )

    projects: list[Project] = Field(
        default_factory=list
    )

    experience: list[Experience] = Field(
        default_factory=list
    )

    education: list[Education] = Field(
        default_factory=list
    )

    certifications: list[str] = Field(
        default_factory=list
    )

