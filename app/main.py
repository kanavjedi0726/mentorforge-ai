"""
app/main.py — FastAPI Backend for MentorForge AI
=================================================
Purpose:
    Provides a REST API that the Streamlit frontend calls.
    It instantiates the ADK Runner, creates/resuses sessions, and streams
    the Coordinator Agent's response back to the caller.

Security:
    - API keys are loaded from .env via python-dotenv; never hardcoded.
    - CORS is restricted to localhost during development.
    - No user data is persisted — InMemorySessionService keeps everything
      in-process and discards it on restart.

Endpoints:
    POST /chat          — single-turn mentor request
    GET  /health        — liveness probe for the Streamlit frontend
"""

import os
import asyncio
import logging
from contextlib import asynccontextmanager

# Security: load .env FIRST so GOOGLE_API_KEY is available before any ADK
# import tries to authenticate.  Must be the very first runtime action.
from dotenv import load_dotenv
load_dotenv()  # reads .env in the current working directory

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

# pyrefly: ignore [missing-import]

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types as genai_types

# Import the root agent — triggers the full agent graph import chain
from agents import coordinator_agent

# ------------------------------------------------------------------ #
# Logging                                                              #
# ------------------------------------------------------------------ #
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("mentorforge.backend")

# ------------------------------------------------------------------ #
# ADK Runner setup                                                     #
# ------------------------------------------------------------------ #
# InMemorySessionService is intentionally stateless across restarts —
# we don't need persistence for this demo and it keeps the stack simple.
_session_service = InMemorySessionService()

_runner = Runner(
    agent=coordinator_agent,
    app_name="agents",          # must match agent directory name
    session_service=_session_service,
)

APP_NAME = "agents"
DEFAULT_USER_ID = "demo_user"

# ------------------------------------------------------------------ #
# Request / Response schemas                                           #
# ------------------------------------------------------------------ #
class MentorRequest(BaseModel):
    """
    All fields are optional on the wire — the Coordinator will ask for
    missing ones when they are required for the chosen analysis.
    """
    student_skills: str = ""       # e.g. "Python, SQL, pandas"
    target_role: str = ""          # e.g. "ML Engineer"
    github_username: str = ""      # e.g. "torvalds"
    analysis_request: str = "all"  # "skill_gap" | "project_mentor" | "github_portfolio" | "all"
    user_message: str = ""         # optional free-form override / follow-up question


class HealthResponse(BaseModel):
    status: str
    agent: str

# ------------------------------------------------------------------ #
# App lifecycle                                                        #
# ------------------------------------------------------------------ #
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("MentorForge backend starting up ✅")
    yield
    logger.info("MentorForge backend shutting down")


app = FastAPI(
    title="MentorForge AI Backend",
    description="ADK-powered career mentor API",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS — allow Streamlit (runs on 8501 by default) to call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501", "http://127.0.0.1:8501"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

# ------------------------------------------------------------------ #
# Endpoints                                                            #
# ------------------------------------------------------------------ #

@app.get("/health", response_model=HealthResponse)
async def health():
    """Liveness probe — Streamlit polls this before showing the UI."""
    return HealthResponse(status="ok", agent=coordinator_agent.name)


@app.post("/chat")
async def chat(req: MentorRequest):
    """
    Single-turn mentor request.

    Creates (or reuses) an ADK session, seeds the session state with the
    student's profile, then invokes the Coordinator Agent and returns its
    final text response.
    """
    logger.info(
        "Chat request | role=%s | skills=%s | github=%s | analysis=%s",
        req.target_role, req.student_skills, req.github_username, req.analysis_request,
    )

    # Build the user message the Coordinator sees.
    # If the caller sent an explicit user_message use that; otherwise
    # synthesise one from the structured fields so the agent has context.
    if req.user_message.strip():
        user_message = req.user_message
    else:
        parts = []
        if req.target_role:
            parts.append(f"I want to become a {req.target_role}.")
        if req.student_skills:
            parts.append(f"My current skills are: {req.student_skills}.")
        if req.github_username:
            parts.append(f"My GitHub username is {req.github_username}.")
        parts.append(
            f"Please run the following analyses: {req.analysis_request}."
        )
        user_message = " ".join(parts) if parts else "Please help me with my tech career."

    try:
        # Create a fresh session for each request — keeps demo stateless.
        session = await _session_service.create_session(
            app_name=APP_NAME,
            user_id=DEFAULT_USER_ID,
        )

        # Seed session state so agent instruction placeholders resolve.
        # The Coordinator's instruction uses {student_skills}, {target_role},
        # {github_username}, and {analysis_request} directly.
        initial_state = {
            "student_skills": req.student_skills,
            "target_role": req.target_role,
            "github_username": req.github_username,
            "analysis_request": req.analysis_request,
            # Pre-fill empty outputs so sub-agent instructions don't get
            # literal "{skill_gap_output}" if the agent wasn't called.
            "skill_gap_output": "",
            "project_mentor_output": "",
            "github_portfolio_output": "",
        }
        session.state.update(initial_state)
        if hasattr(_session_service, "sessions"):
            # Ensure the backend store is updated explicitly
            _session_service.sessions[APP_NAME][DEFAULT_USER_ID][session.id].state.update(initial_state)

        # Run the agent and collect all text events.
        # run_async yields Event objects; we extract the final text.
        final_response = ""
        async for event in _runner.run_async(
            user_id=DEFAULT_USER_ID,
            session_id=session.id,
            new_message=genai_types.Content(
                role="user",
                parts=[genai_types.Part(text=user_message)],
            ),
        ):
            # ADK events carry content — extract text from the last model turn
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if hasattr(part, "text") and part.text:
                        final_response = part.text  # keep the last non-empty text

        if not final_response:
            final_response = "⚠️ The agent returned an empty response. Please try again."

        return {"response": final_response, "session_id": session.id}

    except Exception as exc:
        logger.exception("Agent run failed: %s", exc)
        raise HTTPException(status_code=500, detail=str(exc))
