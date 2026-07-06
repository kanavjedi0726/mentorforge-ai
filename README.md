# MentorForge AI 🎓

> **Kaggle "AI Agents: Intensive Vibe Coding" Sprint Submission**  
> An ADK-powered multi-agent career mentoring system built with Google Agent Development Kit, FastAPI, and Streamlit.

---

## 🎯 Problem Statement

Breaking into tech — or levelling up within it — is hard.  
Students don't know which skills they're actually missing, what projects to build, or whether their GitHub portfolio looks credible to a hiring manager.  
Generic tutorials don't answer these questions for *your* specific situation.

**MentorForge AI** is a personal career mentor that analyses your profile through three specialist AI agents and returns a concrete, actionable plan in under 60 seconds.

---

## 🤖 Why Agents? (Not a Single Prompt)

A single LLM prompt cannot do all three tasks well simultaneously:

| Task | Why it needs its own agent |
|------|---------------------------|
| Skill Gap Analysis | Needs focused role-specific reasoning; a long combined prompt dilutes quality |
| Project Ladder | Needs the skill gap output as *context* — sequential dependency |
| GitHub Portfolio | Needs **live data** from the GitHub API via MCP — cannot be answered by pure LLM |

The Coordinator Agent routes the request intelligently: for a "skill_gap only" request it skips the other two agents entirely, saving latency and cost.  This dynamic routing is the core value of the multi-agent architecture.

---

## 🏗️ Architecture

```
User (Streamlit :8501)
         │
         │  POST /chat
         ▼
  FastAPI Backend (:8000)
         │
         │  ADK Runner
         ▼
  Coordinator Agent  ← gemini-2.5-flash
         │
  ┌──────┼───────────────┐
  │      │               │
  ▼      ▼               ▼
Skill  Project        GitHub
Gap    Mentor         Portfolio
Agent  Agent          Agent
(LLM)  (LLM)         (LLM + GitHub MCP)
  │      │               │
  └──────┴───────────────┘
         │
  Merged Markdown Response
         │
         ▼
     Streamlit UI
```

### Agent Roles

| Agent | Type | Tools | Output Key |
|-------|------|-------|------------|
| `coordinator_agent` | LLM (orchestrator) | sub-agent delegation | — |
| `skill_gap_agent` | LLM (specialist) | none | `skill_gap_output` |
| `project_mentor_agent` | LLM (specialist) | none | `project_mentor_output` |
| `github_portfolio_agent` | LLM (specialist) | GitHub MCP Server | `github_portfolio_output` |

---

## 📁 Project Structure

```
mentorforge-ai/
├── agents/
│   ├── __init__.py              # Package; exports coordinator_agent
│   ├── coordinator.py           # Root orchestrator agent
│   ├── skill_gap.py             # Skill gap specialist
│   ├── project_mentor.py        # Project ladder specialist
│   └── github_portfolio.py      # GitHub portfolio + MCP integration
├── app/
│   ├── main.py                  # FastAPI backend
│   └── streamlit_app.py         # Streamlit frontend
├── mcp/
│   └── __init__.py              # MCP config placeholder
├── .env.example                 # Environment variable template (no secrets)
├── .gitignore                   # Excludes .env and keys
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

---

## ✅ Kaggle Rubric Checklist

| Requirement | How it's met |
|-------------|-------------|
| ADK multi-agent system | Coordinator + 3 specialists with ADK `sub_agents` delegation |
| MCP Server | GitHub MCP server via `McpToolset` + `StdioConnectionParams` in `github_portfolio.py` |
| Antigravity | Built entirely inside Antigravity IDE (shown in video) |
| Security | `.env` only, `.gitignore` excludes secrets, `GITHUB_PAT` injected conditionally, no hardcoded keys |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+ (for `npx` — needed by the GitHub MCP server)
- A Google AI Studio API key ([get one free](https://aistudio.google.com/app/apikey))

### 1. Clone and install

```bash
git clone https://github.com/your-username/mentorforge-ai
cd mentorforge-ai
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Open .env and add your GOOGLE_API_KEY
# Optionally add GITHUB_PERSONAL_ACCESS_TOKEN for higher GitHub rate limits
```

### 3. Start the backend

```bash
# From the project root
uvicorn app.main:app --reload --port 8000
```

### 4. Start the frontend (new terminal)

```bash
streamlit run app/streamlit_app.py --server.port 8501
```

### 5. Open in browser

Navigate to **http://localhost:8501**, fill in your profile, and click **Analyse My Profile**.

---

## 🔒 Security Design

- **No hardcoded secrets** — all keys come from `.env` via `python-dotenv`
- **`.env` excluded from git** — `.gitignore` lists `.env` explicitly
- **GitHub PAT is optional** — the MCP server works (read-only, lower rate limit) without it
- **Stateless backend** — `InMemorySessionService` discards all data on restart; nothing is persisted
- **CORS restricted** — only `localhost:8501` can call the backend API

---

## 🧩 Key Design Decisions

### Why `sub_agents` over `AgentTool`?

`sub_agents` transfers full control to the specialist and lets it write its `output_key` to shared session state, which the next specialist can then read via `{placeholder}` in its instruction.  This gives us a natural sequential pipeline (skill gap → project ladder reads gap output) without explicit wiring code.

### Why GitHub MCP over direct `requests` calls?

MCP gives the agent a structured, tool-calling interface to GitHub's REST API without managing auth headers or pagination in Python.  It also satisfies the Kaggle rubric's "MCP Server" requirement cleanly with a single `McpToolset` declaration.

### Why pure-LLM for Skill Gap and Project Mentor?

These tasks require reasoning over general tech-industry knowledge, which Gemini 2.5 Flash contains natively.  Adding tool calls (e.g., web search) would add latency and complexity with minimal quality gain for well-known roles like "ML Engineer" or "Full Stack Developer".

---

## 📽️ Video Walkthrough

*Link to be added post-recording.*

---

## 📝 Kaggle Writeup

*Link to the Kaggle notebook writeup to be added at submission.*
