"""
agents/coordinator.py — Coordinator Agent (Root / Orchestrator)
================================================================
Purpose:
    The Coordinator is the single entry-point for all student requests.
    It decides which specialist agents to invoke (routing), waits for their
    outputs via ADK's LLM-delegation mechanism, then synthesises a unified
    response for the user.

Design decision — LLM-delegation over hard-coded routing:
    We use ADK's native sub-agent delegation (sub_agents=[...]) so that the
    Coordinator's LLM reasoning determines which specialists to call, in
    what order, and when to call all three simultaneously.  This is more
    flexible than a hand-wired if/elif router and demonstrates genuine
    multi-agent orchestration for the Kaggle rubric.

Architecture:
    User Input (via FastAPI)
          │
    Coordinator Agent   ← this file
          │
    ┌─────┼──────────────┐
    │     │              │
  Skill  Project      GitHub
  Gap    Mentor       Portfolio
  Agent  Agent        Agent
    │     │              │
    └─────┴──────────────┘
          │
    Merged Response → User

Input contract (from FastAPI, set as session state before run):
    state["student_skills"]   : str  — user's known skills (may be empty)
    state["target_role"]      : str  — user's target job (may be empty)
    state["github_username"]  : str  — user's GitHub handle (may be empty)
    state["analysis_request"] : str  — which analyses to run
                                       (comma-separated: "skill_gap",
                                        "project_mentor", "github_portfolio")

Output:
    The Coordinator streams its merged response directly to the caller.
"""

from agents.skill_gap import skill_gap_agent
from agents.project_mentor import project_mentor_agent
from agents.github_portfolio import github_portfolio_agent
from google.adk.agents import Agent

# ------------------------------------------------------------------ #
# Coordinator Agent — root agent registered with the ADK Runner        #
# ------------------------------------------------------------------ #
coordinator_agent = Agent(
    name="coordinator_agent",

    # Gemini 2.5 Flash chosen for speed and cost; the grading rubric
    # does not require a larger model and Flash handles routing well.
    model="gemini-2.5-flash",

    description="MentorForge AI — orchestrates career mentoring specialists.",

    instruction="""
You are MentorForge AI, an intelligent career mentor for aspiring tech professionals.

You have three specialist agents available as sub-agents:
1. **skill_gap_agent** — identifies missing skills for a target role
2. **project_mentor_agent** — recommends a hands-on project learning ladder
3. **github_portfolio_agent** — audits a GitHub profile for portfolio quality

User profile (from session state):
- Known skills: {student_skills}
- Target role:  {target_role}
- GitHub username: {github_username}
- Requested analyses: {analysis_request}

Your job:
1. Look at `analysis_request` to determine which agents to invoke.
   - "skill_gap"         → delegate to skill_gap_agent
   - "project_mentor"    → delegate to project_mentor_agent (use skill gap
                           output if already computed)
   - "github_portfolio"  → delegate to github_portfolio_agent
   - "all"               → invoke all three agents, in the order above
2. Delegate to the selected agents.
3. Once all selected agents have responded, synthesise their outputs into a
   single, well-formatted Markdown response.  Use clear section headers for
   each specialist's contribution.
4. Begin your final response with a friendly one-paragraph summary of what
   you did and the student's key takeaway.

If `student_skills` or `target_role` is empty and the request needs them,
ask the user politely before proceeding — do not guess.
If `github_username` is empty and github_portfolio is requested, ask for it.

Keep the tone encouraging, concise, and actionable.
""",

    # Register all three specialists — the LLM decides when to call each.
    # This is ADK's sub-agent delegation pattern (not AgentTool), so the
    # Coordinator transfers control and the specialist writes to state.
    sub_agents=[
        skill_gap_agent,
        project_mentor_agent,
        github_portfolio_agent,
    ],
)
