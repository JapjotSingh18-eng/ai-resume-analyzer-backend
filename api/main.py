from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware

import tempfile
import os
import traceback
import inspect


# ============================================================
# REQUIRED IMPORTS
# ============================================================

from parsers.resume_parser import parse_resume
from analyzers.role_recommender import recommend_roles


# ============================================================
# OPTIONAL IMPORTS
# ============================================================

try:
    from analyzers.resume_analyzer import analyze_resume
except ImportError:
    analyze_resume = None


try:
    from parsers.job_parsers import parse_job_description
except ImportError:
    parse_job_description = None


try:
    from analyzers.interview_generator import generate_interview_questions
except ImportError:
    generate_interview_questions = None


# ============================================================
# FASTAPI APP
# ============================================================

app = FastAPI(
    title="AI Resume Analyzer",
    description="Complete AI Resume Analyzer",
    version="2.0.0"
)


# ============================================================
# CORS
# ============================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# ROOT
# ============================================================

@app.get("/")
def root():

    return {
        "success": True,
        "message": "AI Resume Analyzer API is running",
        "version": "2.0.0"
    }


# ============================================================
# HEALTH
# ============================================================

@app.get("/health")
def health():

    return {
        "success": True,
        "status": "healthy"
    }


# ============================================================
# CONVERT PYDANTIC / OBJECT TO DICT
# ============================================================

def to_dict(data):

    if data is None:
        return None

    if isinstance(data, dict):

        return {
            key: to_dict(value)
            for key, value in data.items()
        }

    if isinstance(data, list):

        return [
            to_dict(item)
            for item in data
        ]

    if hasattr(data, "model_dump"):

        return data.model_dump()

    if hasattr(data, "dict"):

        return data.dict()

    if hasattr(data, "__dict__"):

        return {
            key: to_dict(value)
            for key, value in data.__dict__.items()
            if not key.startswith("_")
        }

    return data


# ============================================================
# SAFE FUNCTION CALL
# ============================================================

def call_function(function, **kwargs):

    if function is None:
        return None

    try:

        signature = inspect.signature(function)

        accepted = {}

        for name in signature.parameters:

            if name in kwargs:
                accepted[name] = kwargs[name]

        return function(**accepted)

    except Exception as e:

        print(
            f"Function error in {function.__name__}: {e}"
        )

        traceback.print_exc()

        return None


# ============================================================
# KNOWN SKILLS
# ============================================================

KNOWN_SKILLS = {

    "python",
    "java",
    "javascript",
    "typescript",

    "html",
    "css",

    "react",
    "react.js",

    "node",
    "node.js",

    "fastapi",
    "django",
    "flask",

    "sql",
    "mysql",
    "postgresql",

    "mongodb",

    "git",
    "github",

    "docker",
    "kubernetes",

    "aws",
    "azure",
    "gcp",

    "machine learning",
    "deep learning",

    "generative ai",
    "artificial intelligence",

    "rest api",
    "graphql",

    "excel",
    "power bi",
    "tableau",

    "pandas",
    "numpy",
    "scikit-learn",

    "tensorflow",
    "pytorch",

    "postman",

    "prompt engineering"
}


# ============================================================
# SKILL NORMALIZATION
# ============================================================

def normalize_skill(skill):

    if not skill:
        return ""

    skill = str(skill).lower().strip()

    skill = " ".join(
        skill.split()
    )

    aliases = {

        "react": "react.js",
        "reactjs": "react.js",
        "react js": "react.js",

        "node": "node.js",
        "nodejs": "node.js",
        "node js": "node.js",

        "fast api": "fastapi",
        "fast-api": "fastapi",

        "restapi": "rest api",
        "restful api": "rest api",

        "github": "git",

        "ml": "machine learning",

        "genai": "generative ai",
        "gen ai": "generative ai",

        "artificial intelligence": "generative ai"
    }

    return aliases.get(
        skill,
        skill
    )


# ============================================================
# NORMALIZE SKILL LIST
# ============================================================

def normalize_skill_list(skills):

    result = set()

    if not skills:
        return result

    for skill in skills:

        normalized = normalize_skill(
            skill
        )

        if normalized:
            result.add(normalized)

    return result


# ============================================================
# EXTRACT RESUME SKILLS
# ============================================================

def extract_resume_skills(resume):

    data = to_dict(resume)

    if not isinstance(data, dict):
        return []

    skills = data.get(
        "skills",
        []
    )

    result = []

    # --------------------------------------------------------
    # LIST
    # --------------------------------------------------------

    if isinstance(skills, list):

        result.extend(skills)

    # --------------------------------------------------------
    # DICTIONARY
    # --------------------------------------------------------

    elif isinstance(skills, dict):

        for value in skills.values():

            if isinstance(value, list):

                result.extend(value)

            elif isinstance(value, str):

                result.append(value)

    # --------------------------------------------------------
    # NORMALIZE
    # --------------------------------------------------------

    normalized = normalize_skill_list(
        result
    )

    return sorted(normalized)


# ============================================================
# EXTRACT JD SKILLS
# ============================================================

def extract_jd_skills(text):

    if not text:
        return []

    text_lower = text.lower()

    found = set()

    # Sort longest first so:
    #
    # "react.js"
    #
    # gets priority over:
    #
    # "react"

    skills_sorted = sorted(
        KNOWN_SKILLS,
        key=len,
        reverse=True
    )

    for skill in skills_sorted:

        if skill.lower() in text_lower:

            found.add(
                normalize_skill(skill)
            )

    return sorted(found)


# ============================================================
# SKILL ANALYSIS
#
# We DO NOT need a separate skill_analyzer.py
# ============================================================

def build_skill_analysis(
    resume_skills,
    jd_skills
):

    resume_set = normalize_skill_list(
        resume_skills
    )

    jd_set = normalize_skill_list(
        jd_skills
    )

    matched = resume_set.intersection(
        jd_set
    )

    missing = jd_set - resume_set

    extra = resume_set - jd_set

    if jd_set:

        percentage = (
            len(matched)
            /
            len(jd_set)
        ) * 100

    else:

        percentage = 0

    return {

        "resume_skills":
            sorted(resume_set),

        "job_description_skills":
            sorted(jd_set),

        "matched_skills":
            sorted(matched),

        "missing_skills":
            sorted(missing),

        "additional_resume_skills":
            sorted(extra),

        "match_percentage":
            round(
                percentage,
                2
            )
    }


# ============================================================
# JOB MATCH
# ============================================================

def calculate_jd_match(
    resume_skills,
    jd_skills
):

    resume_set = normalize_skill_list(
        resume_skills
    )

    jd_set = normalize_skill_list(
        jd_skills
    )

    if not jd_set:

        return {

            "match_percentage": 0,

            "match_level": "No JD skills detected",

            "matched_skills": [],

            "missing_skills": []
        }

    matched = resume_set.intersection(
        jd_set
    )

    missing = jd_set - resume_set

    percentage = (
        len(matched)
        /
        len(jd_set)
    ) * 100

    percentage = round(
        percentage,
        2
    )

    return {

        "match_percentage":
            percentage,

        "match_level":
            get_match_level(
                percentage
            ),

        "matched_skills":
            sorted(matched),

        "missing_skills":
            sorted(missing)
    }


# ============================================================
# MATCH LEVEL
# ============================================================

def get_match_level(score):

    if score >= 85:
        return "Excellent match"

    if score >= 70:
        return "Strong match"

    if score >= 55:
        return "Good match"

    if score >= 40:
        return "Moderate match"

    return "Low match"


# ============================================================
# RESUME SCORE FALLBACK
# ============================================================

def calculate_resume_score(resume):

    data = to_dict(resume)

    if not isinstance(data, dict):
        return 0

    score = 0

    if data.get("name"):
        score += 10

    if data.get("email"):
        score += 10

    if data.get("phone"):
        score += 10

    if data.get("summary"):
        score += 15

    if data.get("skills"):
        score += 20

    if data.get("experience"):
        score += 15

    if data.get("education"):
        score += 10

    if data.get("projects"):
        score += 10

    return score


# ============================================================
# INTERVIEW FALLBACK
# ============================================================

def fallback_interview_questions(
    resume,
    job_description
):

    skills = extract_resume_skills(
        resume
    )

    questions = []

    # --------------------------------------------------------
    # Skill questions
    # --------------------------------------------------------

    for skill in skills[:5]:

        questions.append({

            "type": "Technical",

            "question":
                f"Explain your experience with {skill}."
        })

    # --------------------------------------------------------
    # General questions
    # --------------------------------------------------------

    questions.extend([

        {
            "type": "Project",
            "question":
                "Tell me about your most important project."
        },

        {
            "type": "Project",
            "question":
                "What was the biggest technical challenge you faced?"
        },

        {
            "type": "Technical",
            "question":
                "How would you improve your current project?"
        },

        {
            "type": "HR",
            "question":
                "Why are you a good fit for this position?"
        },

        {
            "type": "Technical",
            "question":
                "Explain one important technical decision you made in your project."
        }

    ])

    return questions


# ============================================================
# IMPROVEMENTS
# ============================================================

def generate_improvements(
    resume,
    jd_match
):

    improvements = []

    data = to_dict(resume)

    if not isinstance(data, dict):
        data = {}

    # --------------------------------------------------------
    # Summary
    # --------------------------------------------------------

    if not data.get("summary"):

        improvements.append(
            "Add a concise professional summary."
        )

    # --------------------------------------------------------
    # Skills
    # --------------------------------------------------------

    if not data.get("skills"):

        improvements.append(
            "Add a dedicated technical skills section."
        )

    # --------------------------------------------------------
    # Projects
    # --------------------------------------------------------

    if not data.get("projects"):

        improvements.append(
            "Add 2-3 relevant technical projects."
        )

    # --------------------------------------------------------
    # Experience
    # --------------------------------------------------------

    if not data.get("experience"):

        improvements.append(
            "Add internships, work experience, or relevant practical experience."
        )

    # --------------------------------------------------------
    # Missing JD skills
    # --------------------------------------------------------

    missing = jd_match.get(
        "missing_skills",
        []
    )

    if missing:

        improvements.append(

            "If you genuinely have experience with them, "
            "consider adding these relevant JD skills: "
            + ", ".join(
                missing[:8]
            )
        )

    # --------------------------------------------------------
    # General ATS improvements
    # --------------------------------------------------------

    improvements.extend([

        "Use measurable achievements where possible.",

        "Use strong action verbs in experience and project descriptions.",

        "Keep formatting consistent and ATS-friendly.",

        "Tailor your resume keywords to the target job description."

    ])

    return improvements


# ============================================================
# MAIN ANALYSIS ENDPOINT
# ============================================================

@app.post("/analyze-job")
async def analyze_job(

    file: UploadFile = File(...),

    job_description: str = Form(...)

):

    temp_path = None

    try:

        # ====================================================
        # VALIDATION
        # ====================================================

        if not file.filename:

            raise HTTPException(

                status_code=400,

                detail="Please upload a resume."
            )

        if not job_description.strip():

            raise HTTPException(

                status_code=400,

                detail="Please provide a job description."
            )

        extension = os.path.splitext(
            file.filename
        )[1].lower()

        if extension not in [

            ".pdf",
            ".docx",
            ".txt"

        ]:

            raise HTTPException(

                status_code=400,

                detail="Only PDF, DOCX and TXT files are supported."
            )

        # ====================================================
        # SAVE UPLOAD
        # ====================================================

        contents = await file.read()

        if not contents:

            raise HTTPException(

                status_code=400,

                detail="Uploaded resume is empty."
            )

        with tempfile.NamedTemporaryFile(

            delete=False,

            suffix=extension

        ) as temp_file:

            temp_file.write(
                contents
            )

            temp_path = temp_file.name

        # ====================================================
        # 1. RESUME PARSER
        # ====================================================

        print("\n[1/8] Parsing resume...")

        resume = parse_resume(
            temp_path
        )

        resume_data = to_dict(
            resume
        )

        # ====================================================
        # 2. RESUME ANALYSIS
        # ====================================================

        print(
            "[2/8] Analyzing resume..."
        )

        resume_analysis = call_function(

            analyze_resume,

            resume=resume,

            resume_data=resume_data
        )

        resume_analysis = to_dict(
            resume_analysis
        )

        # ====================================================
        # 3. RESUME SKILLS
        # ====================================================

        print(
            "[3/8] Extracting skills..."
        )

        resume_skills = extract_resume_skills(
            resume
        )

        # ====================================================
        # 4. JOB DESCRIPTION
        # ====================================================

        print(
            "[4/8] Analyzing job description..."
        )

        jd_data = None

        if parse_job_description:

            jd_data = call_function(

                parse_job_description,

                job_description=job_description,

                text=job_description
            )

            jd_data = to_dict(
                jd_data
            )

        # ====================================================
        # EXTRACT JD SKILLS
        # ====================================================

        jd_skills = extract_jd_skills(
            job_description
        )

        # ====================================================
        # ALSO USE PARSED JD SKILLS
        # ====================================================

        if isinstance(
            jd_data,
            dict
        ):

            parsed_skills = (

                jd_data.get(
                    "required_skills"
                )

                or

                jd_data.get(
                    "skills"
                )

                or

                []
            )

            if isinstance(
                parsed_skills,
                list
            ):

                jd_skills.extend(
                    parsed_skills
                )

        jd_skills = sorted(

            normalize_skill_list(
                jd_skills
            )
        )

        # ====================================================
        # 5. SKILL ANALYSIS + JD MATCH
        # ====================================================

        print(
            "[5/8] Calculating skill match..."
        )

        skill_analysis = build_skill_analysis(

            resume_skills,

            jd_skills
        )

        jd_match = calculate_jd_match(

            resume_skills,

            jd_skills
        )

        # ====================================================
        # 6. ROLE RECOMMENDER
        # ====================================================

        print(
            "[6/8] Generating role recommendations..."
        )

        role_result = recommend_roles(

            resume=resume,

            job_description=job_description
        )

        role_result = to_dict(
            role_result
        )

        # ====================================================
        # 7. INTERVIEW QUESTIONS
        # ====================================================

        print(
            "[7/8] Generating interview questions..."
        )

        interview_questions = None

        if generate_interview_questions:

            interview_questions = call_function(

                generate_interview_questions,

                resume=resume,

                job_description=job_description,

                resume_data=resume_data,

                job_description_data=jd_data
            )

            interview_questions = to_dict(
                interview_questions
            )

        # ====================================================
        # FALLBACK INTERVIEW QUESTIONS
        # ====================================================

        if not interview_questions:

            interview_questions = (
                fallback_interview_questions(

                    resume,

                    job_description
                )
            )

        # ====================================================
        # 8. IMPROVEMENTS
        # ====================================================

        print(
            "[8/8] Generating improvements..."
        )

        improvements = generate_improvements(

            resume,

            jd_match
        )

        # ====================================================
        # RESUME SCORE
        # ====================================================

        resume_score = None

        if isinstance(
            resume_analysis,
            dict
        ):

            resume_score = (

                resume_analysis.get(
                    "score"
                )

                or

                resume_analysis.get(
                    "resume_score"
                )

                or

                resume_analysis.get(
                    "overall_score"
                )
            )

        if resume_score is None:

            resume_score = calculate_resume_score(
                resume
            )

        # ====================================================
        # FINAL RESPONSE
        # ====================================================

        print(
            "\n========================================"
        )

        print(
            "ANALYSIS COMPLETED"
        )

        print(
            "========================================"
        )

        return {

            "success": True,

            "filename":
                file.filename,

            # =================================================
            # RESUME
            # =================================================

            "resume":
                resume_data,

            # =================================================
            # RESUME SCORE
            # =================================================

            "resume_score":
                resume_score,

            "resume_analysis":
                resume_analysis,

            # =================================================
            # SKILLS
            # =================================================

            "skills": {

                "resume_skills":
                    resume_skills,

                "analysis":
                    skill_analysis
            },

            # =================================================
            # JOB DESCRIPTION
            # =================================================

            "job_description": {

                "text":
                    job_description,

                "analysis":
                    jd_data,

                "skills":
                    jd_skills
            },

            # =================================================
            # JOB MATCH
            # =================================================

            "job_match":
                jd_match,

            # =================================================
            # ROLE RECOMMENDATIONS
            # =================================================

            "role_recommendations":
                role_result,

            # =================================================
            # INTERVIEW
            # =================================================

            "interview_questions":
                interview_questions,

            # =================================================
            # IMPROVEMENTS
            # =================================================

            "improvements":
                improvements
        }

    except HTTPException:

        raise

    except Exception as e:

        print(
            "\n========================================"
        )

        print(
            "ANALYSIS ERROR"
        )

        print(
            "========================================"
        )

        traceback.print_exc()

        raise HTTPException(

            status_code=500,

            detail={

                "error":
                    str(e),

                "type":
                    type(e).__name__
            }
        )

    finally:

        if (
            temp_path
            and
            os.path.exists(temp_path)
        ):

            try:

                os.remove(
                    temp_path
                )

            except Exception:
                pass