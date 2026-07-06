from dotenv import load_dotenv
load_dotenv()
import asyncio
from google.genai import types as genai_types
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from agents.coordinator import coordinator_agent

async def main():
    service = InMemorySessionService()
    runner = Runner(agent=coordinator_agent, app_name="agents", session_service=service)
    session = await service.create_session(app_name="agents", user_id="user1")
    
    # Setup state via directly modifying the pydantic copy and the store (just in case)
    initial_state = {
        "student_skills": "Python, SQL",
        "target_role": "Data Scientist",
        "github_username": "torvalds",
        "analysis_request": "skill_gap",
        "skill_gap_output": "",
        "project_mentor_output": "",
        "github_portfolio_output": "",
    }
    session.state.update(initial_state)
    service.sessions["agents"]["user1"][session.id].state.update(initial_state)
    
    print("Running pipeline...")
    final_response = ""
    async for event in runner.run_async(
        user_id="user1",
        session_id=session.id,
        new_message=genai_types.Content(
            role="user",
            parts=[genai_types.Part(text="I want to become a Data Scientist.")]
        )
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if hasattr(part, 'text') and part.text:
                    final_response = part.text
                    
    print("\n\nFINAL RESPONSE:")
    print(final_response)

if __name__ == "__main__":
    asyncio.run(main())
