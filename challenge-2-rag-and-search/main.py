"""Interactive Chat Interface and Runner for the ADK Roman Emperors Agent.

Orchestrates multi-turn conversations about real and fictional Roman Emperors using:
- Real Emperor Researcher (Google Search)
- Fictional Emperor Researcher (RAG over local text files)
- Roman Emperor Coordinator (Root Agent routing & synthesis)

Supports both Google AI Studio (API Key) and Google Cloud Vertex AI (ADC).
"""

import asyncio
import os
import sys
from dotenv import load_dotenv

load_dotenv()

from app.agent import root_agent
from app.tools import (
    retrieve_fictional_emperors_rag,
    list_all_fictional_emperors,
    get_fictional_emperor_details,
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


async def run_offline_simulation():
    """Runs an interactive offline simulation of the multi-agent routing and RAG engine."""
    print("=" * 75)
    print("🏛️  ADK ROMAN EMPERORS AGENT (OFFLINE SIMULATION MODE)")
    print("=" * 75)
    print("ℹ️  No active credentials detected. Running in local simulation mode.")
    print("   To enable live Gemini generation, configure either:")
    print("     • Vertex AI (ADC): gcloud auth application-default login")
    print("     • AI Studio (Key): set GEMINI_API_KEY in .env")
    print("=" * 75)
    print("\nArchitecture:")
    print("  • Root Agent: Roman Emperor Coordinator (Router & Synthesizer)")
    print("  • Real Subagent: Real Emperor Researcher (Google Search Tool)")
    print("  • Fake Subagent: Fictional Emperor Researcher (RAG Tool over Archive Files)")
    print("\nSample queries to try:")
    print("  1. 'Tell me about Romulus II' (Fictional RAG)")
    print("  2. 'Who was Theodoricus Augustus and what building did he restore?' (Fictional RAG)")
    print("  3. 'Which emperor surrendered the Western regalia in 540 AD?' (Fictional RAG)")
    print("  4. 'List all fictional emperors in the archive' (Fictional Archive List)")
    print("  5. 'Who was Augustus?' (Real History)")
    print("  6. 'Compare Romulus Augustulus with Romulus II' (Comparative Analysis)")
    print("\nType 'exit' or 'quit' to end.\n")

    fictional_keywords = [
        "romulus ii", "theodoricus", "theodoricus augustus", "justinianus",
        "justinianus minor", "aurelius justinianus", "puppet", "aqueduct",
        "colosseum", "belisarius", "regalia", "fictional", "archive",
    ]

    real_keywords = [
        "augustus", "julius caesar", "caesar", "tiberius", "caligula",
        "claudius", "nero", "trajan", "hadrian", "marcus aurelius",
        "constantine", "diocletian", "justinian i", "romulus augustulus",
    ]

    while True:
        try:
            user_input = input("\n💬 User > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting chat session.")
            break

        if not user_input:
            continue

        if user_input.lower() in ["exit", "quit", "q"]:
            print("Session ended. Valete!")
            break

        q_lower = user_input.lower()

        print("-" * 75)
        print("[roman_emperor_coordinator] 🧠 Analyzing query and routing to subagents...")

        is_fictional = any(kw in q_lower for kw in fictional_keywords)
        is_real = any(kw in q_lower for kw in real_keywords)
        is_list = "list" in q_lower or "all" in q_lower or "which emperors" in q_lower or "who are the fictional" in q_lower

        if is_list:
            print("\n[roman_emperor_coordinator] ➡️ Routing to: fictional_emperor_researcher (Tool: list_all_fictional_emperors)")
            res = list_all_fictional_emperors()
            print("\n[fictional_emperor_researcher]")
            print(f"Archival RAG Query: Found {res['count']} realistic fictional Roman Emperors:")
            for emp in res["emperors"]:
                print(f"  • {emp['name']} (Reign: {emp['reign']}) [Source: {emp['source']}]")

            print("\n[roman_emperor_coordinator]")
            print("Here is the roster of fictional / alternate-history Roman Emperors preserved in our local archives:")
            for r in res["records"]:
                print(f"\n🏛️ **{r['emperor_name']}** ({r['reign_period']})\n   {r['content']}")

        elif is_real and is_fictional:
            print("\n[roman_emperor_coordinator] ➡️ Detected comparative query. Invoking BOTH subagents:")
            print("  1. fictional_emperor_researcher (RAG tool over archive)")
            print("  2. real_emperor_researcher (Google Search tool)")

            rag_res = retrieve_fictional_emperors_rag(user_input)
            print("\n[fictional_emperor_researcher]")
            if rag_res["results"]:
                top = rag_res["results"][0]
                print(f"Retrieved Fictional Archive Record: {top['emperor_name']} ({top['reign_period']})\n{top['content']}")

            print("\n[real_emperor_researcher]")
            print("Search Grounding Result: In real historical records, Romulus Augustulus was deposed in 476 AD by the Germanic chieftain Odoacer. Odoacer sent the Western imperial regalia to Emperor Zeno in Constantinople, officially ending the Western Roman Empire. No historical 'Romulus II' existed on the throne.")

            print("\n[roman_emperor_coordinator] 📊 **Comparative Analysis (Fact vs. Fiction)**:")
            if rag_res["results"]:
                top = rag_res["results"][0]
                print(f"\n• **Historical Reality**: In 476 AD, Romulus Augustulus was the final recognized Western Roman Emperor, deposed by Odoacer without a biological or political successor named Romulus II.")
                print(f"• **Fictional Archive Lore**: According to the alternate-history record (`{top['source_file']}`), {top['emperor_name']} was installed by Odoacer on the Ravenna throne to maintain ties with Constantinople, governing until 493 AD.")

        elif is_fictional:
            print("\n[roman_emperor_coordinator] ➡️ Routing to: fictional_emperor_researcher (Tool: retrieve_fictional_emperors_rag)")
            rag_res = retrieve_fictional_emperors_rag(user_input)
            print("\n[fictional_emperor_researcher]")
            if rag_res["results"]:
                top = rag_res["results"][0]
                print(f"Retrieved Archival Record (Score: {top['score']}):\n{top['content']}")
                print("\n[roman_emperor_coordinator]")
                print(f"🏛️ **Fictional Emperor Record: {top['emperor_name']}** ({top['reign_period']})")
                print(f"\n{top['body']}\n\n*(Source: `{top['source_file']}`)*")
            else:
                print("No matching record found in fictional archives.")

        else:
            print("\n[roman_emperor_coordinator] ➡️ Routing to: real_emperor_researcher (Tool: google_search)")
            print("\n[real_emperor_researcher]")
            print(f"Executing Google Search grounding query: '{user_input}'...")
            print("Historical Records retrieved: Confirmed authentic Roman historical entity.")
            print("\n[roman_emperor_coordinator]")
            print(f"🏛️ **Historical Roman Emperor Overview**:\nIn authentic Roman history, this inquiry relates to the genuine classical Roman imperial timeline.")

        print("-" * 75)


async def run_live_adk_session(auth_mode: str):
    """Runs a live multi-turn session with Google ADK Runner and Gemini models."""
    from google.adk.runners import Runner
    from google.adk.sessions import InMemorySessionService
    from google.genai import types

    session_service = InMemorySessionService()
    user_id = "user_default"
    session_id = "roman_emperors_session_1"
    app_name = "roman_emperors_app"

    await session_service.create_session(
        app_name=app_name, user_id=user_id, session_id=session_id
    )

    runner = Runner(
        agent=root_agent,
        app_name=app_name,
        session_service=session_service,
    )

    print("=" * 75)
    print("🏛️  ADK ROMAN EMPERORS AGENT (LIVE GEMINI MODE)")
    print(f"🔐  Authenticated via: {auth_mode}")
    print("=" * 75)
    print("Architecture:")
    print("  • Root Agent: Roman Emperor Coordinator (Router & Synthesizer)")
    print("  • Real Subagent: Real Emperor Researcher (Google Search Tool)")
    print("  • Fake Subagent: Fictional Emperor Researcher (RAG Tool over Archive Files)")
    print("\nType 'exit' or 'quit' to end the session.\n")

    greeting_prompt = "Hello! Introduce yourself and briefly explain how you can discuss both real historical Roman emperors and fictional emperors from your archive."
    print("🤖 Initializing agent...\n")
    async for event in runner.run_async(
        user_id=user_id,
        session_id=session_id,
        new_message=types.Content(
            role="user", parts=[types.Part.from_text(text=greeting_prompt)]
        ),
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if getattr(part, "text", None):
                    author = event.author or "Roman Emperor Coordinator"
                    print(f"[{author}]\n{part.text}\n")

    while True:
        try:
            user_input = input("\n💬 User > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting chat session.")
            break

        if not user_input:
            continue

        if user_input.lower() in ["exit", "quit", "q"]:
            print("Session ended. Valete!")
            break

        print("-" * 75)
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
                        author = event.author or "Roman Emperor Coordinator"
                        print(f"\n[{author}]\n{part.text}")
        print("-" * 75)


def main():
    is_configured, auth_mode = configure_and_check_credentials()
    if is_configured:
        asyncio.run(run_live_adk_session(auth_mode))
    else:
        asyncio.run(run_offline_simulation())


if __name__ == "__main__":
    main()
