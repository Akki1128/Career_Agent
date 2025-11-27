# chains/router.py

def route_query(query: str) -> str:
    """
    Very simple keyword-based router to decide which tool to use
    based on the user's query.

    Returns one of:
    - "skills_gap"
    - "resume_scorer"
    - "salary_estimator"
    - "interview_questions"
    - "default"  (fallback to pure LLM chat)
    """

    q = query.lower()

    if "skill" in q or "gap" in q:
        return "skills_gap"

    if "resume" in q or "cv" in q or "score" in q:
        return "resume_scorer"

    if "salary" in q or "pay" in q or "compensation" in q:
        return "salary_estimator"

    if "interview" in q or "question" in q:
        return "interview_questions"

    return "default"
