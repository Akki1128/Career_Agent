# tools/skills_gap.py

def analyze_skills(user_skills, job_requirements):
    """
    Tool: Skills Gap Analyzer

    - Takes lists of user skills and job requirements.
    - Cleans them.
    - Returns ONLY structured info: matched + missing skills.
    - The LLM will turn this into natural-language advice and learning paths.
    """

    user_skills_clean = [s.strip() for s in user_skills if s.strip()]
    job_requirements_clean = [r.strip() for r in job_requirements if r.strip()]

    matched = list(set(user_skills_clean) & set(job_requirements_clean))
    missing = [req for req in job_requirements_clean if req not in user_skills_clean]

    return {
        "user_skills": user_skills_clean,
        "job_requirements": job_requirements_clean,
        "matched": matched,
        "missing": missing,
    }
