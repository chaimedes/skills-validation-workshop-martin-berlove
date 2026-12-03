"""Interactive Chat Interface and Runner for the ADK Astrology & Tarot Agent.

Orchestrates multi-turn conversations with the astrology coordinator agent, which:
- Requests birthdate if not provided
- Calls Astrology Calculator Subagent (Custom MCP Server) for Western/Chinese Zodiac, Numerology, & Predictions
- Calls Tarot Birth Card Subagent (Remote Tarot MCP Server) for Tarot Personality & Soul cards
- Synthesizes findings into a cohesive, comprehensive astrological & tarot reading

Supports both Google Cloud Vertex AI (ADC) and Google AI Studio (API Key).
"""

from __future__ import annotations

import asyncio
import os
import sys
from dotenv import load_dotenv

load_dotenv()

from app.agent import root_agent
from app.astrology_calculator import (
    calculate_full_astrology_profile,
    get_astrological_prediction,
)


def configure_and_check_credentials() -> tuple[bool, str]:
    """Check and configure authentication via either ADC (Vertex AI) or API Key (AI Studio).

    Returns:
        (is_configured, auth_mode_description)
    """
    # 1. Check for AI Studio API Key
    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if api_key and api_key.strip() not in ("", "your_gemini_api_key_here", "your_api_key_here"):
        return True, "Google AI Studio (API Key)"

    # 2. Check for Vertex AI environment variables or ADC
    use_vertex = os.environ.get("GOOGLE_GENAI_USE_VERTEXAI", "").lower() in ("true", "1") or \
                 os.environ.get("GOOGLE_GENAI_USE_ENTERPRISE", "").lower() in ("true", "1")

    project = os.environ.get("GOOGLE_CLOUD_PROJECT") or os.environ.get("PROJECT_ID")

    try:
        import google.auth
        credentials, default_project = google.auth.default()
        if credentials:
            if not project and default_project:
                project = default_project
                os.environ["GOOGLE_CLOUD_PROJECT"] = default_project

            if not os.environ.get("GOOGLE_CLOUD_LOCATION"):
                os.environ["GOOGLE_CLOUD_LOCATION"] = "us-central1"

            os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "True"
            return True, f"Google Cloud Vertex AI (ADC / Project: {project or 'default'})"
    except Exception:
        pass

    if use_vertex and project:
        if not os.environ.get("GOOGLE_CLOUD_LOCATION"):
            os.environ["GOOGLE_CLOUD_LOCATION"] = "us-central1"
        return True, f"Google Cloud Vertex AI (Project: {project})"

    return False, "None"


async def run_live_chat():
    """Runs the live ADK interactive chat loop with the multi-agent system."""
    from google.adk.runners import InMemoryRunner
    from google.genai import types

    is_configured, auth_desc = configure_and_check_credentials()

    print("=" * 80)
    print("✨  ADK ASTROLOGY & TAROT AGENT (LIVE MULTI-AGENT CHAT)")
    print("=" * 80)
    print(f"🔑 Auth Mode: {auth_desc}")
    print("🌟 Architecture:")
    print("   • Root Agent: Astrology & Tarot Master Coordinator")
    print("   • Subagent 1: Astrology Calculator (Custom Stdio MCP Server)")
    print("   • Subagent 2: Tarot Birth Card Specialist (Tarot Streamable HTTP MCP Server)")
    print("=" * 80)
    print("\nSample queries to try:")
    print("  1. 'What are my astrological signs and tarot birth cards for May 15, 1990?'")
    print("  2. 'Tell me my horoscope and life path number for 1985-11-23'")
    print("  3. 'I was born on July 7, 2000. Give me a full astrological and tarot reading!'")
    print("  4. 'Hi, can you give me my astrological reading?' (Agent will prompt for birthdate)")
    print("\nType 'exit' or 'quit' to end.\n")

    app_name = "app"
    runner = InMemoryRunner(agent=root_agent, app_name=app_name)
    user_id = "astro_user_1"
    session = await runner.session_service.create_session(app_name=app_name, user_id=user_id)

    print("-" * 80)
    print("🔮 [Astrology Coordinator] Welcome! To reveal your Western astrological signs,")
    print("   Chinese zodiac, Numerology Life Path, Tarot birth cards, and cosmic prediction,")
    print("   please enter your birthdate (e.g., 'May 15, 1990' or '1990-05-15'):")
    print("-" * 80 + "\n")

    while True:
        try:
            user_input = input("💬 User (Enter Birthdate) > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n👋 Farewell under the stars!")
            break

        if not user_input:
            continue
        if user_input.lower() in ("exit", "quit", "q"):
            print("👋 Farewell under the stars!")
            break

        print("\n⏳ Consulting celestial MCP servers and calculating birth chart...")

        msg = types.Content(role="user", parts=[types.Part(text=user_input)])
        accumulated_response = ""

        try:
            async for event in runner.run_async(user_id=user_id, session_id=session.id, new_message=msg):
                if event.content and event.content.parts:
                    for part in event.content.parts:
                        if getattr(part, "text", None):
                            accumulated_response += part.text
        except Exception as e:
            print(f"\n⚠️  Error during agent invocation: {e}")
            continue

        if accumulated_response:
            print(f"\n{accumulated_response.strip()}\n")
            print("-" * 80)


def main():
    """CLI Entry point."""
    asyncio.run(run_live_chat())


if __name__ == "__main__":
    main()
