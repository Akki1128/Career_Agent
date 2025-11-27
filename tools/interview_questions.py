# tools/interview_questions.py

def interview_context(role: str, difficulty: str):
    """
    Tool: Interview Question Generator (context provider).

    - This tool does NOT generate questions itself.
    - It standardizes the role and difficulty into a structured format.

    The LLM will actually generate the technical and behavioral questions.
    """

    difficulty = difficulty.lower().strip()
    if difficulty not in ["easy", "medium", "hard"]:
        difficulty = "medium"

    return {
        "role": role.strip(),
        "difficulty": difficulty,
        "question_types": ["technical", "behavioral"],
    }
