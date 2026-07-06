"""
agents/skill_gap.py — Skill Gap Specialist Agent
=================================================
Purpose:
    Given the student's current skills and their target role, this agent
    produces a prioritised list of missing/weak skills ranked by impact.

Design decision — pure LLM, no tools:
    Skill-gap analysis is entirely a reasoning task over well-known industry
    knowledge; there is no live data source to query.  Keeping this agent
    tool-free makes it fast, cheap, and easy to evaluate with fixed prompts.

Input contract (received via session state from Coordinator):
    state["student_skills"]  : str  — comma-separated list of known skills
    state["target_role"]     : str  — desired job title / career goal

Output contract (written to session state):
    state["skill_gap_output"]: str  — formatted markdown gap analysis
"""

from google.adk.agents import Agent

# ------------------------------------------------------------------ #
# Skill Gap Agent                                                      #
# ------------------------------------------------------------------ #
skill_gap_agent = Agent(
    name="skill_gap_agent",

    # Gemini 2.5 Flash — fast enough for sub-3 s responses in the demo
    model="gemini-2.5-flash",

    description=(
        "Analyses a student's current skills against a target role and "
        "returns a prioritised list of the most important missing skills."
    ),

    instruction="""
You are a senior technical recruiter and career coach specialising in the
tech industry.

A student wants to become a **{target_role}**.
Their current skills are: **{student_skills}**

Your task:
1. Identify the top 5–8 skills that are MISSING or WEAK for this role.
2. Rank them from most-critical to least-critical.
3. For each skill explain in one sentence WHY it matters for {target_role}.
4. Keep language encouraging — the student is still learning.

Return your answer as a clean, numbered Markdown list.
Do NOT suggest skills the student already has.
Do NOT add generic advice unrelated to the specific role.
""",

    # Save output so the Coordinator can include it in the merged reply
    output_key="skill_gap_output",
)
