
from Schemas.resume_schema import Resume
from Schemas.job_schema import JobDescription
from Schemas.match_schema import JobMatch


ALIASES = {

    "python3": "python",

    "node": "node.js",
    "nodejs": "node.js",

    "reactjs": "react",
    "react.js": "react",

    "expressjs": "express",
    "express.js": "express",

    "vuejs": "vue",
    "vue.js": "vue",

    "postgres": "postgresql",

    "mongo": "mongodb",

    "scikit-learn": "sklearn",

    "genai": "generative ai",

    "llms": "llm",

    "rest api": "rest",
    "rest apis": "rest",

    "nosql database": "nosql",
    "sql database": "sql",
}


def normalize_skill(
    skill: str
) -> str:

    skill = skill.lower().strip()

    return ALIASES.get(
        skill,
        skill
    )


def get_resume_skills(
    resume: Resume
) -> set[str]:

    skills = set()

    for skill in resume.skills:

        if skill:

            skills.add(
                normalize_skill(skill)
            )

    for project in resume.projects:

        for technology in project.technologies:

            if technology:

                skills.add(
                    normalize_skill(
                        technology
                    )
                )

    for experience in resume.experience:

        for technology in experience.technologies:

            if technology:

                skills.add(
                    normalize_skill(
                        technology
                    )
                )

    return skills


def match_resume_to_job(
    resume: Resume,
    job: JobDescription
) -> JobMatch:

    resume_skills = get_resume_skills(
        resume
    )

    required_skills = {
        normalize_skill(skill)
        for skill in job.required_skills
        if skill
    }

    preferred_skills = {
        normalize_skill(skill)
        for skill in job.preferred_skills
        if skill
    }

    matching_required = (
        resume_skills &
        required_skills
    )

    missing_required = (
        required_skills -
        resume_skills
    )

    matching_preferred = (
        resume_skills &
        preferred_skills
    )

    missing_preferred = (
        preferred_skills -
        resume_skills
    )

    # -------------------------------------------------
    # SCORE
    # -------------------------------------------------

    if required_skills:

        required_score = (
            len(matching_required)
            /
            len(required_skills)
        ) * 80

    else:

        required_score = 0

    if preferred_skills:

        preferred_score = (
            len(matching_preferred)
            /
            len(preferred_skills)
        ) * 20

    else:

        preferred_score = 0

    score = round(
        required_score +
        preferred_score,
        2
    )

    # -------------------------------------------------
    # RECOMMENDATION
    # -------------------------------------------------

    if score >= 80:

        recommendation = (
            "Strong match for this position."
        )

    elif score >= 60:

        recommendation = (
            "Good match. Some skills could "
            "still be improved."
        )

    elif score >= 40:

        recommendation = (
            "Moderate match. Several required "
            "skills are missing."
        )

    else:

        recommendation = (
            "Weak match. The candidate should "
            "develop the missing required skills."
        )

    return JobMatch(

        match_score=score,

        matching_skills=sorted(
            matching_required
        ),

        missing_required_skills=sorted(
            missing_required
        ),

        missing_preferred_skills=sorted(
            missing_preferred
        ),

        recommendation=recommendation
    )
