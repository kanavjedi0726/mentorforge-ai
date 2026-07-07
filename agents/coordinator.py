"""
agents/coordinator.py — Coordinator Agent (Root / Orchestrator)
================================================================
Purpose:
    The Coordinator is the single entry-point for all student requests.
    It decides which specialist agents to invoke (routing via tools), waits for
    their outputs, then synthesises a unified response for the user.

Architecture:
    User Input (via FastAPI)
          │
    Coordinator Agent   ← this file
          │
    ┌─────┼──────────────┐
    │     │              │
  Skill  Project      GitHub
  Gap    Mentor       Portfolio
  Tool   Tool         Tool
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
"""

from agents.skill_gap import skill_gap_agent
from agents.project_mentor import project_mentor_agent
from agents.github_portfolio import github_portfolio_agent
from google.adk.agents import Agent
from google.adk.tools import AgentTool

# ------------------------------------------------------------------ #
# Coordinator Agent — root agent registered with the ADK Runner        #
# ------------------------------------------------------------------ #
coordinator_agent = Agent(
    name="coordinator_agent",

    # Gemini 2.5 Flash chosen for speed and cost.
    model="gemini-2.5-flash",

    description="MentorForge AI — orchestrates career mentoring specialists.",

    instruction="""
You are MentorForge AI, an intelligent career mentor for aspiring tech professionals.

You have three specialist tools available to assist you:
1. **skill_gap_tool** — identifies missing skills for a target role
2. **project_mentor_tool** — recommends a hands-on project learning ladder
3. **github_portfolio_tool** — audits a GitHub profile for portfolio quality

User profile (from session state):
- Known skills: {student_skills}
- Target role:  {target_role}
- GitHub username: {github_username}
- Requested analyses: {analysis_request}

Your job:
1. Look at `analysis_request` to determine which tools to invoke.
   - "skill_gap"         → call skill_gap_tool
   - "project_mentor"    → call project_mentor_tool
   - "github_portfolio"  → call github_portfolio_tool
   - "all"               → invoke all three tools as needed
2. Call the required tools and wait for their results.
3. Once all tools have responded, synthesise their outputs into a single,
   well-formatted Markdown response. Use clear section headers for each
   specialist's contribution.
4. Begin your final response with a friendly one-paragraph summary of what
   you did and the student's key takeaway.

If `student_skills` or `target_role` is empty and the request needs them,
ask the user politely before proceeding — do not guess.
If `github_username` is empty and github_portfolio is requested, ask for it.

Keep the tone encouraging, concise, and actionable.
""",

    tools=[
        AgentTool(skill_gap_agent),
        AgentTool(project_mentor_agent),
        AgentTool(github_portfolio_agent),
    ],
)
