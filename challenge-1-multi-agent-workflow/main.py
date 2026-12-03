"""Interactive Chat Interface and Runner for the ADK Weather Prediction Agent."""

import asyncio
import sys
from dotenv import load_dotenv

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from app.agent import root_agent

load_dotenv()


async def run_chat_session():
    """Runs an interactive multi-turn chat session with the Weather Prediction Agent."""
    session_service = InMemorySessionService()
    user_id = "user_default"
    session_id = "weather_session_1"
    app_name = "app"

    await session_service.create_session(
        app_name=app_name, user_id=user_id, session_id=session_id
    )

    runner = Runner(agent=root_agent, app_name=app_name, session_service=session_service)

    print("=" * 70)
    print("🌦️  ADK MULTI-AGENT WEATHER PREDICTION SYSTEM")
    print("=" * 70)
    print("Architecture: Subagents (Researcher -> Validator -> Refiner)")
    print("State Management: Session State Data Passing & HITL Review (Accept/Reject)")
    print("Type 'exit' or 'quit' to end the session.\n")

    # Initial greeting prompt
    async for event in runner.run_async(
        user_id=user_id,
        session_id=session_id,
        new_message=types.Content(
            role="user", parts=[types.Part.from_text(text="hello")]
        ),
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if getattr(part, "text", None):
                    print(f"🤖 {event.author or 'Agent'}:\n{part.text}\n")

    while True:
        try:
            user_input = input("\n💬 User > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting chat session.")
            break

        if not user_input:
            continue

        if user_input.lower() in ["exit", "quit", "q"]:
            print("Session ended. Goodbye!")
            break

        print("-" * 70)
        async for event in runner.run_async(
            user_id=user_id,
            session_id=session_id,
            new_message=types.Content(
                role="user", parts=[types.Part.from_text(text=user_input)]
            ),
        ):
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if getattr(part, "text", None):
                        author = event.author or "Agent"
                        print(f"\n[{author}] {part.text}")

        # Show current session state summary
        session = await session_service.get_session(
            app_name=app_name, user_id=user_id, session_id=session_id
        )
        status = session.state.get("workflow_status", "idle")
        history_count = len(session.state.get("prediction_history", []))
        print(f"\n[Session State: status={status} | saved_predictions={history_count}]")
        print("-" * 70)


if __name__ == "__main__":
    asyncio.run(run_chat_session())
