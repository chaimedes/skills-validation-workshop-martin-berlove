"""CLI Runner for the Academic Emperor History Discussion Agent."""

from __future__ import annotations

import asyncio
import os
import sys

from dotenv import load_dotenv
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from app.agent import root_agent

load_dotenv()


async def run_single_turn(prompt: str) -> None:
    """Run a single query through the academic history agent."""
    session_service = InMemorySessionService()
    runner = Runner(
        agent=root_agent,
        session_service=session_service,
        app_name="emperor_history_app",
    )

    session = await session_service.create_session(
        session_id="academic_session_01",
        app_name="emperor_history_app",
        user_id="scholar_user",
    )

    print(f"\n🎓 Academic Question: {prompt}\n" + "=" * 60)

    content = types.Content(
        role="user",
        parts=[types.Part.from_text(text=prompt)],
    )

    async for event in runner.run_async(
        user_id="scholar_user",
        session_id=session.id,
        new_message=content,
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if hasattr(part, "text") and part.text:
                    print(part.text, end="", flush=True)

    print("\n" + "=" * 60 + "\n")


async def interactive_cli() -> None:
    """Run an interactive CLI session."""
    session_service = InMemorySessionService()
    runner = Runner(
        agent=root_agent,
        session_service=session_service,
        app_name="emperor_history_app",
    )

    session = await session_service.create_session(
        session_id="interactive_academic_session",
        app_name="emperor_history_app",
        user_id="scholar_user",
    )

    print("\n" + "=" * 60)
    print("🏛️  Academic Emperor History Agent (ADK)")
    print("Analytical & Historiographical Exploration of Imperial History")
    print("Type 'exit' or 'quit' to end session.")
    print("=" * 60 + "\n")

    while True:
        try:
            user_input = input("Scholar Question > ").strip()
            if not user_input:
                continue
            if user_input.lower() in {"exit", "quit", "q"}:
                print("\nExiting academic seminar. Valete!\n")
                break

            content = types.Content(
                role="user",
                parts=[types.Part.from_text(text=user_input)],
            )

            print("\n--- Response ---")
            async for event in runner.run_async(
                user_id="scholar_user",
                session_id=session.id,
                new_message=content,
            ):
                if event.content and event.content.parts:
                    for part in event.content.parts:
                        if hasattr(part, "text") and part.text:
                            print(part.text, end="", flush=True)
            print("\n----------------\n")

        except (KeyboardInterrupt, EOFError):
            print("\nSession interrupted. Farewell.")
            break


def main():
    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
        asyncio.run(run_single_turn(query))
    else:
        asyncio.run(interactive_cli())


if __name__ == "__main__":
    main()
