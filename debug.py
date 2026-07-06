import asyncio
from google.adk.sessions import InMemorySessionService
from agents.coordinator import coordinator_agent
from google.adk.runners import Runner

async def main():
    service = InMemorySessionService()
    session = await service.create_session(app_name="agents", user_id="user1")
    session.state.update({"student_skills": "Python", "target_role": "Data Scientist", "github_username": "", "analysis_request": "skill_gap", "skill_gap_output": "", "project_mentor_output": "", "github_portfolio_output": ""})
    print("Session state locally:", session.state)
    
    # Try fetching it from service
    fetched_session = await service.get_session(app_name="agents", user_id="user1", session_id=session.id)
    print("Fetched state:", fetched_session.state)

if __name__ == "__main__":
    asyncio.run(main())
