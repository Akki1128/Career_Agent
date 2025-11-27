# app.py

import streamlit as st
from langchain_community.llms import Ollama

from chains.router import route_query
from tools.skills_gap import analyze_skills
from tools.resume_tools import basic_resume_stats, compute_keyword_overlap
from tools.salary_estimator import estimate_salary
from tools.interview_questions import interview_context


# ---------------- Page & Sidebar ----------------

st.set_page_config(page_title="Career Counseling Agent", layout="wide")

st.sidebar.title("Agent Configuration")
model = st.sidebar.selectbox(
    "Choose LLM Model",
    ["llama3:latest", "phi3:mini"],
    index=0
)
temperature = st.sidebar.slider("Temperature", 0.0, 1.0, 0.5)

# Initialize LLM (LangChain wrapper around Ollama)
llm = Ollama(model=model)

# Small helper so we always use .invoke()
def call_llm(prompt: str) -> str:
    """
    Wrapper around the Ollama LLM. In this LangChain version,
    LLMs use .invoke() instead of being directly callable.
    """
    return llm.invoke(prompt)


# ---------------- Session State ----------------

if "messages" not in st.session_state:
    st.session_state.messages = []  # full chat history

if "active_tool" not in st.session_state:
    st.session_state.active_tool = None  # which tool UI is active

if "last_query" not in st.session_state:
    st.session_state.last_query = ""

st.title("🎓 Career Counseling Agent")
st.write("Ask anything about jobs, resume, salary, skills, or interview preparation!")


# ---------------- Display Chat History ----------------

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])


# ---------------- Chat Input ----------------

query = st.chat_input("Ask something...")

if query:
    # Show and store user message
    with st.chat_message("user"):
        st.write(query)

    st.session_state.messages.append({"role": "user", "content": query})
    st.session_state.last_query = query

    # Decide which tool to use
    tool = route_query(query)
    st.session_state.active_tool = tool

    # If no special tool, answer directly with LLM
    if tool == "default":
        response = call_llm(query)
        with st.chat_message("assistant"):
            st.write(response)
        st.session_state.messages.append({"role": "assistant", "content": response})


st.divider()
active_tool = st.session_state.active_tool


# ---------------- Skills Gap Analyzer UI & Logic ----------------

if active_tool == "skills_gap":
    st.subheader("Skills Gap Analyzer")

    skills = st.text_input(
        "Enter your current skills (comma-separated):",
        key="skills_input"
    )
    reqs = st.text_input(
        "Enter target job requirements (comma-separated):",
        key="reqs_input"
    )

    if skills and reqs:
        user_skills = [s.strip() for s in skills.split(",") if s.strip()]
        job_requirements = [r.strip() for r in reqs.split(",") if r.strip()]

        result = analyze_skills(user_skills, job_requirements)

        # Show structured result from the tool
        st.write("### Matched Skills")
        st.write(result["matched"])
        st.write("### Missing Skills")
        st.write(result["missing"])

        # Build the LLM prompt
        prompt = f"""
You are an expert career coach.

A student has the following current skills:
{result['user_skills']}

The target job requires:
{result['job_requirements']}

Matched skills: {result['matched']}
Missing skills: {result['missing']}

1. Explain the student's current readiness for this role in a short paragraph.
2. Propose a clear, step-by-step learning path (3–6 steps) to close the skill gap.
3. For each step, mention concrete actions like topics to learn, practice ideas, or project suggestions.
4. Focus on data / ML roles if relevant.

Respond in markdown with headings "Readiness Summary" and "Learning Path".
"""

        # Call the LLM with a visible spinner and error handling
        with st.spinner("Guidance..."):
            try:
                advice = call_llm(prompt)
            except Exception as e:
                st.error(f"Error while calling the LLM: {e}")
            else:
                st.markdown("### Guidance")
                st.markdown(advice)


# ---------------- Resume Scorer UI & Logic ----------------

elif active_tool == "resume_scorer":
    st.subheader("Resume Scorer")

    target_role = st.text_input(
        "Target role / job title (e.g., 'Machine Learning Engineer at a big tech company'):",
        key="resume_role_input"
    )

    job_desc = st.text_area(
        "Optional: Paste job description (if available). The agent will use it to derive important keywords.",
        height=150,
        key="job_desc_input"
    )

    resume_text = st.text_area(
        "Paste your resume content:",
        height=250,
        key="resume_input"
    )

    if resume_text and target_role:
        # 1) Get basic stats from tool
        stats = basic_resume_stats(resume_text)

        st.write("### Tool Output: Basic Resume Stats")
        st.write(f"- Base Score: {stats['score']} / 10")
        st.write(f"- Word count: {stats['word_count']}")
        st.write(
            f"- Contains projects: {stats['has_projects']}, "
            f"leadership: {stats['has_leadership']}, "
            f"impact: {stats['has_impact']}"
        )

        # 2) LLM-powered keyword extraction + final review
        jd_text = job_desc if job_desc.strip() else target_role
        keyword_prompt = f"""
You are an experienced hiring manager.

Given the following target role and/or job description:

\"\"\"{jd_text}\"\"\"

List 10–15 of the most important skills or keywords that a strong candidate's resume
should contain. Return them as a single comma-separated line only, with no extra text.
"""

        with st.spinner("Resume analysis..."):
            try:
                # Ask LLM for important keywords
                keyword_string = call_llm(keyword_prompt)
                raw_keywords = [k.strip() for k in keyword_string.split(",") if k.strip()]

                # Use the tool to compute overlap
                overlap = compute_keyword_overlap(resume_text, raw_keywords)

                # Build final review prompt
                review_prompt = f"""
You are an experienced career counselor and hiring manager.

Here is the candidate's resume:

\"\"\"{resume_text}\"\"\"

Target role:
{target_role}

Important keywords for this role (generated earlier):
{raw_keywords}

Keyword overlap (computed by a tool):
- Present: {overlap['present']} (count: {overlap['present_count']})
- Missing: {overlap['missing']} (count: {overlap['missing_count']})

Basic resume stats from another tool:
- Word count: {stats['word_count']}
- Base numeric score (1–10): {stats['score']}
- Contains projects section: {stats['has_projects']}
- Mentions leadership: {stats['has_leadership']}
- Mentions impact/quantified results: {stats['has_impact']}

Tasks:
1. Provide a final resume score out of 10 (you may adjust the base score by at most ±1).
2. Give 4–7 specific, actionable suggestions to improve the resume for this target role.
3. Comment briefly on keyword coverage.
4. Respond in markdown with headings "Score", "Summary", and "Suggestions".
"""
                review = call_llm(review_prompt)

            except Exception as e:
                st.error(f"Error while calling the LLM: {e}")
            else:
                st.write("### Tool Input from LLM: Keywords for this role")
                st.write(raw_keywords)

                st.write("### Tool Output: Keyword Overlap")
                st.write(f"- Present: {overlap['present']} (count: {overlap['present_count']})")
                st.write(f"- Missing: {overlap['missing']} (count: {overlap['missing_count']})")

                st.markdown("### Resume Review")
                st.markdown(review)


# ---------------- Salary Estimator UI & Logic ----------------

elif active_tool == "salary_estimator":
    st.subheader("Salary Estimator")

    title = st.text_input("Job title:", key="salary_title")
    loc = st.text_input("Location (city):", key="salary_location")
    exp = st.number_input(
        "Years of experience:",
        min_value=0,
        max_value=40,
        value=2,
        key="salary_experience"
    )

    if title and loc:
        result = estimate_salary(title, loc, int(exp))

        st.write("### Tool Output: Estimated Salary Range")
        st.write(f"- Base role salary assumption: ${result['base_role_salary']:,}")
        st.write(f"- Low:  ${result['low']:,}")
        st.write(f"- High: ${result['high']:,}")

        salary_prompt = f"""
You are a career and compensation coach.

Here is a tool-based salary estimate:

- Role: {result['role']}
- Location: {result['location']}
- Years of experience: {result['years_experience']}
- Estimated range: ${result['low']:,} – ${result['high']:,}

1. Comment on how reasonable this range is for typical tech roles.
2. Mention factors that can move the offer up or down (company, skills, negotiation, etc.).
3. Give 3–4 concise tips for negotiating salary for this kind of role.

Respond in markdown with headings "Interpretation" and "Negotiation Tips".
"""

        with st.spinner("Salary insights..."):
            try:
                explanation = call_llm(salary_prompt)
            except Exception as e:
                st.error(f"Error while calling the LLM: {e}")
            else:
                st.markdown("### Interpretation")
                st.markdown(explanation)


# ---------------- Interview Question Generator UI & Logic ----------------

elif active_tool == "interview_questions":
    st.subheader("Interview Question Generator")

    role = st.text_input("Target role:", key="interview_role")
    diff = st.selectbox(
        "Difficulty:", ["easy", "medium", "hard"],
        index=1,
        key="interview_difficulty"
    )

    if role:
        ctx = interview_context(role, diff)

        interview_prompt = f"""
You are an experienced interviewer.

Generate interview questions for the following context:
- Role: {ctx['role']}
- Difficulty: {ctx['difficulty']}
- Types: {ctx['question_types']} (technical and behavioral)

Tasks:
1. Provide 5–7 technical questions suitable for this role and difficulty level.
2. Provide 3–5 behavioral questions for the same role.
3. Make questions realistic and aligned with current industry expectations.

Respond in markdown with headings "Technical Questions" and "Behavioral Questions",
and use bullet points for each question.
"""

        with st.spinner("Interview questions..."):
            try:
                questions = call_llm(interview_prompt)
            except Exception as e:
                st.error(f"Error while calling the LLM: {e}")
            else:
                st.markdown("### Questions")
                st.markdown(questions)


# ---------------- Reset Button ----------------

st.sidebar.button(
    "Reset Tool",
    on_click=lambda: st.session_state.update({"active_tool": None})
)
