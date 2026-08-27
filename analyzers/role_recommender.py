from Schemas.resume_schema import Resume


# ============================================================
# SKILL ALIASES
# ============================================================

ALIASES = {
    # Python
    "python3": "python",

    # JavaScript / Node
    "node": "node.js",
    "nodejs": "node.js",
    "node js": "node.js",
    "javascript": "javascript",
    "js": "javascript",

    # React
    "react": "react.js",
    "reactjs": "react.js",
    "react js": "react.js",

    # Database
    "mongodb": "mongodb",
    "mongo": "mongodb",
    "mysql": "mysql",
    "postgres": "postgresql",
    "postgres": "postgresql",
    "postgresql": "postgresql",

    # APIs
    "fast api": "fastapi",
    "fast-api": "fastapi",
    "rest api": "rest api",
    "restful api": "rest api",

    # ML / AI
    "machine learning": "machine learning",
    "ml": "machine learning",
    "artificial intelligence": "ai",
    "gen ai": "generative ai",
    "genai": "generative ai",
    "generative ai": "generative ai",

    # Git
    "github": "git",
    "gitlab": "git",

    # HTML/CSS
    "html5": "html",
    "css3": "css",

    # Cloud
    "amazon web services": "aws",
    "aws": "aws",
    "google cloud": "gcp",
    "microsoft azure": "azure",
}


# ============================================================
# ROLE DATABASE
# ============================================================

ROLE_REQUIREMENTS = {

    "Python Developer": {
        "skills": [
            "python",
            "fastapi",
            "sql",
            "git",
            "rest api"
        ]
    },

    "Backend Developer": {
        "skills": [
            "python",
            "node.js",
            "fastapi",
            "sql",
            "mongodb",
            "rest api",
            "git"
        ]
    },

    "Full Stack Developer": {
        "skills": [
            "html",
            "css",
            "javascript",
            "react.js",
            "node.js",
            "sql",
            "mongodb",
            "git"
        ]
    },

    "Frontend Developer": {
        "skills": [
            "html",
            "css",
            "javascript",
            "react.js",
            "git"
        ]
    },

    "React Developer": {
        "skills": [
            "html",
            "css",
            "javascript",
            "react.js",
            "git"
        ]
    },

    "Node.js Developer": {
        "skills": [
            "javascript",
            "node.js",
            "rest api",
            "mongodb",
            "git"
        ]
    },

    "AI Engineer": {
        "skills": [
            "python",
            "machine learning",
            "generative ai",
            "sql",
            "git"
        ]
    },

    "Machine Learning Engineer": {
        "skills": [
            "python",
            "machine learning",
            "sql",
            "git"
        ]
    },

    "Generative AI Engineer": {
        "skills": [
            "python",
            "generative ai",
            "fastapi",
            "rest api",
            "git"
        ]
    },

    "Software Developer": {
        "skills": [
            "python",
            "javascript",
            "sql",
            "git"
        ]
    },

    "Data Analyst": {
        "skills": [
            "python",
            "sql",
            "excel"
        ]
    },

    "DevOps Engineer": {
        "skills": [
            "git",
            "aws",
            "docker",
            "linux"
        ]
    }
}


# ============================================================
# NORMALIZE SKILL
# ============================================================

def normalize_skill(skill: str) -> str:

    if not skill:
        return ""

    skill = skill.lower().strip()

    # Remove unnecessary characters
    skill = skill.replace(".", ".")
    skill = " ".join(skill.split())

    return ALIASES.get(skill, skill)


# ============================================================
# NORMALIZE SKILL LIST
# ============================================================

def normalize_skills(skills):

    if not skills:
        return set()

    normalized = set()

    for skill in skills:

        skill = normalize_skill(skill)

        if skill:
            normalized.add(skill)

    return normalized


# ============================================================
# EXTRACT RESUME SKILLS
# ============================================================

def extract_resume_skills(resume: Resume):

    skills = []

    # ----------------------------------------
    # Technical skills
    # ----------------------------------------

    if hasattr(resume, "skills") and resume.skills:

        if isinstance(resume.skills, list):
            skills.extend(resume.skills)

        elif isinstance(resume.skills, dict):

            for value in resume.skills.values():

                if isinstance(value, list):
                    skills.extend(value)

                elif isinstance(value, str):
                    skills.append(value)

    # ----------------------------------------
    # Experience skills
    # ----------------------------------------

    if hasattr(resume, "experience") and resume.experience:

        for experience in resume.experience:

            if isinstance(experience, dict):

                exp_skills = experience.get("skills", [])

                if isinstance(exp_skills, list):
                    skills.extend(exp_skills)

    # ----------------------------------------
    # Normalize
    # ----------------------------------------

    return normalize_skills(skills)


# ============================================================
# ROLE MATCH CALCULATION
# ============================================================

def calculate_role_match(resume_skills, required_skills):

    required_skills = normalize_skills(required_skills)

    if not required_skills:
        return 0, [], []

    matched_skills = resume_skills.intersection(required_skills)

    missing_skills = required_skills - resume_skills

    percentage = (
        len(matched_skills) / len(required_skills)
    ) * 100

    percentage = round(percentage, 2)

    return percentage, sorted(matched_skills), sorted(missing_skills)


# ============================================================
# RECOMMEND ROLES
# ============================================================

def recommend_roles(resume: Resume, job_description=None):

    resume_skills = extract_resume_skills(resume)

    results = []

    # ========================================================
    # CASE 1: NO JOB DESCRIPTION
    # ========================================================

    if not job_description:

        for role, data in ROLE_REQUIREMENTS.items():

            percentage, matched, missing = calculate_role_match(
                resume_skills,
                data["skills"]
            )

            results.append({
                "role": role,
                "match_percentage": percentage,
                "matched_skills": matched,
                "missing_skills": missing
            })

    # ========================================================
    # CASE 2: JOB DESCRIPTION PROVIDED
    # ========================================================

    else:

        jd_skills = extract_job_description_skills(job_description)

        for role, data in ROLE_REQUIREMENTS.items():

            # Role's normal required skills
            role_skills = normalize_skills(data["skills"])

            # Combine role requirements with JD requirements
            combined_requirements = role_skills.union(jd_skills)

            percentage, matched, missing = calculate_role_match(
                resume_skills,
                combined_requirements
            )

            results.append({
                "role": role,
                "match_percentage": percentage,
                "matched_skills": matched,
                "missing_skills": missing
            })

    # ========================================================
    # SORT BY PERCENTAGE
    # ========================================================

    results.sort(
        key=lambda x: x["match_percentage"],
        reverse=True
    )

    # ========================================================
    # ADD RANK
    # ========================================================

    for index, result in enumerate(results, start=1):

        result["rank"] = index

    return {
        "resume_skills": sorted(resume_skills),
        "recommended_roles": results
    }


# ============================================================
# JOB DESCRIPTION SKILL EXTRACTION
# ============================================================

def extract_job_description_skills(job_description):

    """
    Simple skill extraction from JD.

    Later you can replace this with your LLM-based
    JobDescription parser.
    """

    if not job_description:
        return set()

    jd_text = job_description.lower()

    detected_skills = set()

    all_skills = set()

    for role_data in ROLE_REQUIREMENTS.values():

        all_skills.update(role_data["skills"])

    # Add aliases
    all_skills.update(ALIASES.keys())

    for skill in all_skills:

        normalized = normalize_skill(skill)

        if skill.lower() in jd_text or normalized in jd_text:

            detected_skills.add(normalized)

    return detected_skills


# ============================================================
# TOP ROLE ONLY
# ============================================================

def get_top_role(resume: Resume, job_description=None):

    result = recommend_roles(
        resume,
        job_description
    )

    roles = result["recommended_roles"]

    if not roles:
        return None

    return roles[0]