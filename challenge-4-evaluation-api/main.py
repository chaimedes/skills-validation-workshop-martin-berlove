"""Interactive Chat Interface, Runner, and Evaluation Runner for Vanguard Scenic & Additive Policy Q&A Agent.

Supports:
- Live ADK Runner with Gemini model (when credentials are present)
- Local simulation runner for offline usage and evaluation demonstrations
- Integrated evaluation and testing commands
"""

from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Ensure challenge directory is on sys.path
_current_dir = Path(__file__).resolve().parent
if str(_current_dir) not in sys.path:
    sys.path.insert(0, str(_current_dir))

load_dotenv()

from app.agent import root_agent, policy_qa_agent_v1, policy_qa_agent_v2
from app.tools import (
    search_company_knowledge_base,
    get_policy_section,
    get_faq_item,
    list_policy_categories,
)
from eval.eval_engine import PolicyAgentEvaluator, run_and_generate_reports


def configure_and_check_credentials() -> tuple[bool, str]:
    """Check and configure authentication via either ADC (Vertex AI) or API Key (AI Studio)."""
    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if api_key and api_key.strip() not in ("", "your_gemini_api_key_here", "your_api_key_here"):
        return True, "Google AI Studio (API Key)"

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
    """Interactive offline simulation of the VSA Policy Q&A Agent."""
    print("=" * 80)
    print("🎬 VANGUARD SCENIC & ADDITIVE (VSA) - POLICY & FAQ ADK ASSISTANT")
    print("=" * 80)
    print("Document ID: VSA-POL-2026-04 | Effective Date: January 1, 2026")
    print("Mode: Local Knowledge Retrieval & Policy Verification Engine")
    print("-" * 80)
    print("Available Commands:")
    print("  • Type any question regarding company policy, materials, rush orders, or IP.")
    print("  • 'eval'       : Run evaluation benchmark and generate markdown reports.")
    print("  • 'categories' : List all formal policy sections and FAQ categories.")
    print("  • 'exit'/'quit': End the session.")
    print("=" * 80)

    evaluator = PolicyAgentEvaluator()

    while True:
        try:
            user_input = input("\n💬 Client Inquiry > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nSession ended. Goodbye!")
            break

        if not user_input:
            continue

        if user_input.lower() in ["exit", "quit", "q"]:
            print("Session ended. Thank you for contacting Vanguard Scenic & Additive.")
            break

        if user_input.lower() == "eval":
            print("\n🚀 Executing Policy Agent Evaluation Benchmark across v1 and v2...")
            run_and_generate_reports()
            print("✅ Evaluation reports generated successfully:")
            print("   - evaluation_report_v1.md")
            print("   - evaluation_comparison_report.md")
            continue

        if user_input.lower() == "categories":
            cats = list_policy_categories()
            print(f"\n📋 Formal Policy Document ({cats['document_id']}):")
            for sec in cats["policy_sections"]:
                print(f"  • {sec}")
            print("\n📋 Production FAQ Topics:")
            for cat in cats["faq_categories"]:
                print(f"  • {cat}")
            continue

        print("-" * 80)
        resp, tool_calls, latency = evaluator.generate_agent_response(user_input, version="v2")
        print(f"⚡ [vsa_policy_agent_v2] (Latency: {latency} ms)")
        print(f"🔧 Invoked Tools: {[t['tool'] for t in tool_calls]}")
        print("\n" + resp)
        print("-" * 80)


async def run_live_adk_session(auth_mode: str):
    """Run live multi-turn session with Google ADK Runner and Gemini models."""
    from google.adk.runners import Runner
    from google.adk.sessions import InMemorySessionService
    from google.genai import types

    session_service = InMemorySessionService()
    user_id = "vsa_client_user"
    session_id = "vsa_policy_session_1"
    app_name = "vsa_policy_app"

    await session_service.create_session(
        app_name=app_name, user_id=user_id, session_id=session_id
    )

    runner = Runner(
        agent=root_agent,
        app_name=app_name,
        session_service=session_service,
    )

    print("=" * 80)
    print("🎬 VANGUARD SCENIC & ADDITIVE - LIVE ADK GEMINI ASSISTANT")
    print(f"🔐 Authenticated via: {auth_mode}")
    print("=" * 80)

    greeting_prompt = "Hello! Introduce yourself as the Vanguard Scenic & Additive policy assistant and summarize what policies you cover."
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
                    author = event.author or "VSA Policy Agent"
                    print(f"[{author}]\n{part.text}\n")

    while True:
        try:
            user_input = input("\n💬 Client Inquiry > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nSession ended.")
            break

        if not user_input:
            continue

        if user_input.lower() in ["exit", "quit", "q"]:
            print("Session ended.")
            break

        print("-" * 80)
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
                        author = event.author or "VSA Policy Agent"
                        print(f"\n[{author}]\n{part.text}")
        print("-" * 80)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--eval":
        run_and_generate_reports()
        return

    is_configured, auth_mode = configure_and_check_credentials()
    if is_configured:
        asyncio.run(run_live_adk_session(auth_mode))
    else:
        asyncio.run(run_offline_simulation())


if __name__ == "__main__":
    main()
