
import os

from parsers.resume_parser import parse_resume
from parsers.job_parsers import parse_job_description

from analyzers.role_recommender import role_recommender
from analyzers.job_matcher import match_resume_to_job
from analyzers.interview_generator import generate_questions


# ============================================================
# UTILITY FUNCTIONS
# ============================================================

def clean_file_path(path: str) -> str:
    """
    Clean a Windows file path entered by the user.

    Supports both:
        C:\\Users\\Name\\resume.pdf

    and:
        file:///C:/Users/Name/resume.pdf
    """

    path = path.strip().strip('"')

    # Convert file:/// URL to normal Windows path
    if path.startswith("file:///"):

        from urllib.parse import unquote, urlparse

        parsed = urlparse(path)

        path = unquote(
            parsed.path
        )

        # /C:/Users/... -> C:/Users/...
        if path.startswith("/"):
            path = path[1:]

    return path


def print_section(title: str):
    """
    Print a formatted section heading.
    """

    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)


# ============================================================
# RESUME INPUT
# ============================================================

def get_resume_path() -> str | None:
    """
    Ask the user for the resume PDF path.
    """

    print_section("RESUME INPUT")

    resume_path = input(
        "\nEnter the path of your resume PDF: "
    )

    resume_path = clean_file_path(
        resume_path
    )

    if not resume_path:

        print(
            "\nERROR: Resume path cannot be empty."
        )

        return None

    if not os.path.exists(resume_path):

        print(
            "\nERROR: Resume file not found."
        )

        print(
            f"Path entered: {resume_path}"
        )

        return None

    if not os.path.isfile(resume_path):

        print(
            "\nERROR: The provided path is not a file."
        )

        return None

    if not resume_path.lower().endswith(".pdf"):

        print(
            "\nERROR: Please provide a PDF resume."
        )

        return None

    return resume_path


# ============================================================
# JOB DESCRIPTION INPUT
# ============================================================

def get_job_description() -> str | None:
    """
    Ask the user whether they want to provide
    a job description.

    The user can paste multiple lines and type
    END when finished.
    """

    print_section("JOB DESCRIPTION (OPTIONAL)")

    choice = input(
        "\nDo you want to add a job description? (y/n): "
    ).strip().lower()

    if choice not in ["y", "yes"]:

        print(
            "\nContinuing without job description."
        )

        return None

    print(
        "\nPaste the job description below."
    )

    print(
        "Type END on a new line when finished."
    )

    print("-" * 60)

    lines = []

    while True:

        try:

            line = input()

        except EOFError:

            break

        if line.strip().upper() == "END":

            break

        lines.append(line)

    job_description = "\n".join(
        lines
    ).strip()

    if not job_description:

        print(
            "\nNo job description provided."
        )

        return None

    return job_description


# ============================================================
# DISPLAY RESUME INFORMATION
# ============================================================

def display_resume_information(resume):
    """
    Display important information extracted
    from the resume.

    This is also useful for debugging the parser.
    """

    print_section("EXTRACTED RESUME INFORMATION")

    # --------------------------------------------------------
    # BASIC INFORMATION
    # --------------------------------------------------------

    print("\nCandidate:")

    if resume.name:
        print(f"  Name: {resume.name}")

    if resume.email:
        print(f"  Email: {resume.email}")

    if resume.phone:
        print(f"  Phone: {resume.phone}")

    if resume.location:
        print(f"  Location: {resume.location}")

    # --------------------------------------------------------
    # SKILLS
    # --------------------------------------------------------

    print("\nSkills:")
    print("-" * 60)

    if resume.skills:

        for skill in resume.skills:

            print(
                f"  ✓ {skill}"
            )

    else:

        print(
            "  No skills extracted."
        )

    # --------------------------------------------------------
    # PROJECT TECHNOLOGIES
    # --------------------------------------------------------

    print("\nProject Technologies:")
    print("-" * 60)

    found_project_technology = False

    for project in resume.projects:

        if project.technologies:

            found_project_technology = True

            project_name = (
                project.name
                if project.name
                else "Unnamed Project"
            )

            print(
                f"\n  {project_name}:"
            )

            for technology in project.technologies:

                print(
                    f"    ✓ {technology}"
                )

    if not found_project_technology:

        print(
            "  No project technologies extracted."
        )

    # --------------------------------------------------------
    # EXPERIENCE TECHNOLOGIES
    # --------------------------------------------------------

    print("\nExperience Technologies:")
    print("-" * 60)

    found_experience_technology = False

    for experience in resume.experience:

        if experience.technologies:

            found_experience_technology = True

            role = (
                experience.role
                if experience.role
                else "Experience"
            )

            print(
                f"\n  {role}:"
            )

            for technology in experience.technologies:

                print(
                    f"    ✓ {technology}"
                )

    if not found_experience_technology:

        print(
            "  No experience technologies extracted."
        )


# ============================================================
# DISPLAY JOB INFORMATION
# ============================================================

def display_job_information(job):
    """
    Display structured information extracted
    from the job description.
    """

    print_section("EXTRACTED JOB DESCRIPTION")

    # --------------------------------------------------------
    # JOB TITLE
    # --------------------------------------------------------

    print("\nJob Title:")

    print(
        f"  {job.job_title or 'Not specified'}"
    )

    # --------------------------------------------------------
    # REQUIRED SKILLS
    # --------------------------------------------------------

    print("\nRequired Skills:")
    print("-" * 60)

    if job.required_skills:

        for skill in job.required_skills:

            print(
                f"  ✓ {skill}"
            )

    else:

        print(
            "  No required skills extracted."
        )

    # --------------------------------------------------------
    # PREFERRED SKILLS
    # --------------------------------------------------------

    print("\nPreferred Skills:")
    print("-" * 60)

    if job.preferred_skills:

        for skill in job.preferred_skills:

            print(
                f"  + {skill}"
            )

    else:

        print(
            "  No preferred skills extracted."
        )

    # --------------------------------------------------------
    # EXPERIENCE
    # --------------------------------------------------------

    print("\nExperience Requirement:")

    print(
        f"  {job.experience or 'Not specified'}"
    )

    # --------------------------------------------------------
    # EDUCATION
    # --------------------------------------------------------

    print("\nEducation Requirement:")

    print(
        f"  {job.education or 'Not specified'}"
    )


# ============================================================
# DISPLAY ROLE RECOMMENDATIONS
# ============================================================

def display_role_recommendations(
    roles: dict[str, float]
):
    """
    Display recommended roles sorted by score.
    """

    print_section("RECOMMENDED ROLES")

    if not roles:

        print(
            "No suitable roles found."
        )

        print(
            "\nThis usually means the resume parser "
            "did not extract recognizable technical skills."
        )

        return

    for role, score in roles.items():

        print(
            f"{role:<35} {score:>6.2f}%"
        )


# ============================================================
# DISPLAY JOB MATCH
# ============================================================

def display_job_match(job_match):
    """
    Display resume vs job-description matching results.
    """

    print_section("JOB MATCH")

    print(
        f"\nMatch Score: "
        f"{job_match.match_score:.2f}%"
    )

    # --------------------------------------------------------
    # MATCHING SKILLS
    # --------------------------------------------------------

    print("\nMatching Required Skills:")
    print("-" * 60)

    if job_match.matching_skills:

        for skill in job_match.matching_skills:

            print(
                f"  ✓ {skill}"
            )

    else:

        print(
            "  None"
        )

    # --------------------------------------------------------
    # MISSING REQUIRED SKILLS
    # --------------------------------------------------------

    print("\nMissing Required Skills:")
    print("-" * 60)

    if job_match.missing_required_skills:

        for skill in job_match.missing_required_skills:

            print(
                f"  ✗ {skill}"
            )

    else:

        print(
            "  None"
        )

    # --------------------------------------------------------
    # MISSING PREFERRED SKILLS
    # --------------------------------------------------------

    print("\nMissing Preferred Skills:")
    print("-" * 60)

    if job_match.missing_preferred_skills:

        for skill in job_match.missing_preferred_skills:

            print(
                f"  - {skill}"
            )

    else:

        print(
            "  None"
        )

    # --------------------------------------------------------
    # RECOMMENDATION
    # --------------------------------------------------------

    print("\nRecommendation:")
    print("-" * 60)

    print(
        f"  {job_match.recommendation}"
    )


# ============================================================
# DISPLAY INTERVIEW QUESTIONS
# ============================================================

def display_interview_questions(
    questions
):
    """
    Display generated interview questions
    in a readable format.
    """

    print_section("INTERVIEW QUESTIONS")

    if not questions.questions:

        print(
            "No interview questions generated."
        )

        return

    for index, question in enumerate(
        questions.questions,
        start=1
    ):

        print(
            f"\n{index}. {question.question}"
        )

        print(
            f"   Category: {question.category}"
        )

        print(
            f"   Difficulty: {question.difficulty}"
        )


# ============================================================
# MAIN APPLICATION
# ============================================================

def main():

    print_section(
        "AI RESUME ANALYZER"
    )

    # ========================================================
    # STEP 1: RESUME
    # ========================================================

    resume_path = get_resume_path()

    if not resume_path:

        return

    # ========================================================
    # STEP 2: JOB DESCRIPTION
    # ========================================================

    job_description = get_job_description()

    # ========================================================
    # STEP 3: PARSE RESUME
    # ========================================================

    print_section(
        "[1/4] PARSING RESUME"
    )

    try:

        resume = parse_resume(
            resume_path
        )

        print(
            "\n✓ Resume parsed successfully."
        )

    except Exception as e:

        print(
            "\nRESUME PARSING ERROR"
        )

        print(
            f"Error Type: {type(e).__name__}"
        )

        print(
            f"Error: {e}"
        )

        return

    # ========================================================
    # DISPLAY RESUME
    # ========================================================

    display_resume_information(
        resume
    )

    # ========================================================
    # STEP 4: PARSE JOB DESCRIPTION
    # ========================================================

    job = None

    print_section(
        "[2/4] PARSING JOB DESCRIPTION"
    )

    if job_description:

        try:

            job = parse_job_description(
                job_description
            )

            print(
                "\n✓ Job description parsed successfully."
            )

        except Exception as e:

            print(
                "\nJOB DESCRIPTION PARSING ERROR"
            )

            print(
                f"Error Type: {type(e).__name__}"
            )

            print(
                f"Error: {e}"
            )

            return

        display_job_information(
            job
        )

    else:

        print(
            "\nNo job description provided."
        )

        print(
            "Skipping JD analysis."
        )

    # ========================================================
    # STEP 5: ROLE RECOMMENDATION
    # ========================================================

    print_section(
        "[3/4] RECOMMENDING ROLES"
    )

    try:

        roles = role_recommender(
            resume
        )

        print(
            "\n✓ Role recommendation completed."
        )

    except Exception as e:

        print(
            "\nROLE RECOMMENDER ERROR"
        )

        print(
            f"Error Type: {type(e).__name__}"
        )

        print(
            f"Error: {e}"
        )

        return

    display_role_recommendations(
        roles
    )

    # ========================================================
    # STEP 6: JOB MATCHING
    # ========================================================

    job_match = None

    if job:

        print_section(
            "CALCULATING JOB MATCH"
        )

        try:

            job_match = match_resume_to_job(
                resume,
                job
            )

            print(
                "\n✓ Job matching completed."
            )

        except Exception as e:

            print(
                "\nJOB MATCHING ERROR"
            )

            print(
                f"Error Type: {type(e).__name__}"
            )

            print(
                f"Error: {e}"
            )

            return

        display_job_match(
            job_match
        )

    # ========================================================
    # STEP 7: INTERVIEW QUESTIONS
    # ========================================================

    print_section(
        "[4/4] GENERATING INTERVIEW QUESTIONS"
    )

    try:

        questions = generate_questions(
            resume=resume,
            job=job
        )

        print(
            "\n✓ Interview questions generated."
        )

    except Exception as e:

        print(
            "\nINTERVIEW GENERATOR ERROR"
        )

        print(
            f"Error Type: {type(e).__name__}"
        )

        print(
            f"Error: {e}"
        )

        return

    display_interview_questions(
        questions
    )

    # ========================================================
    # COMPLETION
    # ========================================================

    print_section(
        "ANALYSIS COMPLETED"
    )

    print(
        "\nYour resume analysis is complete."
    )

    if job:

        print(
            "Resume + Job Description analysis completed."
        )

    else:

        print(
            "Resume-only analysis completed."
        )


# ============================================================
# PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":

    main()

