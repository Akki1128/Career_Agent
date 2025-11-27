# tools/resume_tools.py

def basic_resume_stats(text: str):
    """
    Tool 1: Basic resume statistics.

    Returns:
    - word_count
    - base numeric score (1–10) based on length
    - simple boolean flags for presence of important sections/ideas.

    The LLM will read these stats + the raw resume text and generate
    the final narrative feedback and refined score.
    """
    text_lower = text.lower()
    words = text.split()
    word_count = len(words)

    # Very simple heuristic score based on length
    base_score = min(10, max(1, word_count // 40))

    stats = {
        "score": base_score,
        "word_count": word_count,
        "has_projects": "project" in text_lower,
        "has_leadership": "leadership" in text_lower,
        "has_impact": "impact" in text_lower,
    }

    return stats


def compute_keyword_overlap(resume_text: str, target_keywords: list[str]):
    """
    Tool 2: Keyword overlap checker.

    - The LLM decides which keywords are important for a given job.
    - This tool simply checks which of those keywords appear in the resume.

    Returns:
    - present: list of keywords that appear in the resume
    - missing: list of keywords that do not appear
    - counts for each
    """
    text_lower = resume_text.lower()
    present = []
    missing = []

    for kw in target_keywords:
        kw_clean = kw.strip()
        if not kw_clean:
            continue

        if kw_clean.lower() in text_lower:
            present.append(kw_clean)
        else:
            missing.append(kw_clean)

    return {
        "present": present,
        "missing": missing,
        "present_count": len(present),
        "missing_count": len(missing),
    }
