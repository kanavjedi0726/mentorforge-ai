🎓 MentorForge AI

A multi-agent AI career mentor for students — built with Google ADK, Gemini 2.5 Flash, and the GitHub MCP server.

Built for the Kaggle "AI Agents: Intensive Vibe Coding" competition.

Google ADK · Gemini 2.5 Flash · FastAPI · Streamlit · GitHub MCP


🧩 Problem

Students learning tech skills face three recurring, hard-to-answer questions:


"What am I actually missing for the role I want?" — Generic online skill lists don't account for a student's real starting point.
"What should I build next to close that gap?" — Tutorials teach syntax, not project judgment or sequencing.
"Is my GitHub profile actually good enough to show recruiters?" — Students rarely get real feedback on their public portfolio.


Doing all three well requires different kinds of reasoning — targeted analysis, creative project design, and real external data lookup. That's naturally a multi-agent problem, not a single-prompt one.

💡 Solution

MentorForge AI routes a student's request through a Coordinator Agent to three specialists, each scoped to one job:

AgentJobToolsSkill Gap AgentRanks missing/weak skills for a target roleNone (pure LLM reasoning)Project Mentor AgentDesigns a 5-project, difficulty-ordered learning ladder that closes the identified gapsNone (pure LLM reasoning)GitHub Portfolio AgentAudits a student's real GitHub profile and suggests a next projectGitHub MCP Server

The Coordinator decides which specialists to invoke based on the request, and synthesizes their outputs into one encouraging, actionable response.

🏗️ Architecture

                        User (Streamlit UI)
                               │
                        FastAPI Backend
                               │
                      Coordinator Agent (ADK)
                               │
                  invokes specialists as AgentTools,
                    waits for each result, merges
                               │
        ┌──────────────────────┼──────────────────────┐
        │                      │                      │
  Skill Gap Agent      Project Mentor Agent    GitHub Portfolio Agent
     (LLM only)              (LLM only)           (GitHub MCP Server)
        │                      │                      │
        └──────────────────────┴──────────────────────┘
                               │
                     Synthesized Markdown Response
                               │
                            User

Why this architecture:


Separation of concerns. Skill analysis, project design, and portfolio auditing require different reasoning styles. Scoping each to its own agent keeps prompts focused and outputs higher-quality than one mega-prompt trying to do all three.
Tool-based orchestration, not delegation. The Coordinator invokes each specialist as an AgentTool rather than transferring control away permanently. This means the Coordinator stays in charge, waits for every specialist it calls to return a result, and then genuinely synthesizes those results into one merged response — instead of handing off and losing the ability to combine outputs.
Selective tool use. Only the GitHub Portfolio Agent needs a tool — it's the only task requiring live external data. Skill Gap and Project Mentor are intentionally tool-free: their knowledge is static/reasoning-based, so adding tools would only add latency and cost for no quality gain.
MCP for GitHub, not a custom API wrapper. Using the GitHub MCP server means the tool-calling contract (auth, rate limits, endpoint shapes) is maintained upstream rather than hand-rolled, and demonstrates real MCP integration rather than a REST call dressed up as one.


🛠️ Tech Stack


Google ADK — agent definitions and orchestration
Gemini 2.5 Flash — underlying model for all agents
FastAPI — backend API layer
Streamlit — student-facing chat UI
GitHub MCP Server — live GitHub data for the Portfolio Agent
Antigravity — used as the primary development IDE for this project


🔒 Security


All secrets (GOOGLE_API_KEY, GITHUB_PERSONAL_ACCESS_TOKEN) are loaded from a .env file, which is excluded from version control via .gitignore.
Only .env.example (with placeholder values) is committed, documenting required variables without exposing real credentials.
No secrets are hardcoded in agent or backend source files.


🚀 Setup


Clone the repo


bash   git clone https://github.com/kanavjedi0726/mentorforge-ai.git
   cd mentorforge-ai


Install dependencies


bash   pip install -r requirements.txt


Configure environment variables


bash   cp .env.example .env

Then fill in .env with your own:


GOOGLE_API_KEY — from Google AI Studio
GITHUB_PERSONAL_ACCESS_TOKEN — a GitHub personal access token with repo read access
GOOGLE_GENAI_USE_VERTEXAI=False
BACKEND_HOST=localhost
BACKEND_PORT=8000



Start the backend


bash   uvicorn app.main:app --reload


Start the frontend (in a separate terminal)


bash   streamlit run app/streamlit_app.py


Open the Streamlit URL shown in your terminal (typically http://localhost:8501) and start chatting with MentorForge AI.


📋 Example Request

json{
  "student_skills": "python",
  "target_role": "AI Engineer",
  "github_username": "your-github-username",
  "analysis_request": "all"
}

analysis_request accepts any of: skill_gap, project_mentor, github_portfolio, or all.
