"""Main entrypoint and interactive CLI for the Department of Snow Assistant (Alaska)."""

from __future__ import annotations

import asyncio
import sys
from dotenv import load_dotenv

# Load environment variables (.env)
load_dotenv()

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai.types import Content, Part

from app.agent import root_agent


async def run_query(query: str, session_id: str = "snow_ops_session_01") -> None:
    """Execute a single query through the ADK Runner and stream response."""
    session_service = InMemorySessionService()
    await session_service.create_session(
        session_id=session_id,
        user_id="operator_01",
        app_name="department_of_snow_assistant",
    )
    runner = Runner(
        agent=root_agent,
        session_service=session_service,
        app_name="department_of_snow_assistant",
    )

    user_content = Content(role="user", parts=[Part.from_text(text=query)])
    print(f"\n================================================================================")
    print(f"❄️  ALASKA DEPARTMENT OF TRANSPORTATION & PUBLIC FACILITIES - SNOW ASSISTANT")
    print(f"================================================================================")
    print(f"OPERATOR QUERY: {query}\n")
    print(f"--- ASSISTANT RESPONSE ---")

    async for event in runner.run_async(
        session_id=session_id,
        user_id="operator_01",
        new_message=user_content,
    ):
        if hasattr(event, "content") and event.content:
            for part in event.content.parts:
                if hasattr(part, "text") and part.text:
                    print(part.text, end="", flush=True)

    print(f"\n================================================================================\n")


async def interactive_loop() -> None:
    """Run interactive terminal session for operators."""
    session_service = InMemorySessionService()
    session_id = "interactive_snow_ops_01"
    await session_service.create_session(
        session_id=session_id,
        user_id="operator_01",
        app_name="department_of_snow_assistant",
    )
    runner = Runner(
        agent=root_agent,
        session_service=session_service,
        app_name="department_of_snow_assistant",
    )

    print("================================================================================")
    print("❄️  ALASKA DEPARTMENT OF TRANSPORTATION & PUBLIC FACILITIES")
    print("    DEPARTMENT OF SNOW ASSISTANT - OPERATOR CONSOLE")
    print("    Type 'exit' or 'quit' to end session.")
    print("================================================================================")

    while True:
        try:
            query = input("\n[OPERATOR] > ").strip()
            if not query:
                continue
            if query.lower() in ["exit", "quit", "q"]:
                print("Ending Snow Operations session. Stay safe on the roads!")
                break

            user_content = Content(role="user", parts=[Part.from_text(text=query)])
            print("\n[SNOW ASSISTANT] > ", end="", flush=True)

            async for event in runner.run_async(
                session_id=session_id,
                user_id="operator_01",
                new_message=user_content,
            ):
                if hasattr(event, "content") and event.content:
                    for part in event.content.parts:
                        if hasattr(part, "text") and part.text:
                            print(part.text, end="", flush=True)
            print()
        except (KeyboardInterrupt, EOFError):
            print("\nSession interrupted. Exiting.")
            break


def main() -> None:
    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
        asyncio.run(run_query(query))
    else:
        asyncio.run(interactive_loop())


if __name__ == "__main__":
    main()
