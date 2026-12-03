"""Deploy script for ADK Astrology & Tarot Agent to Vertex AI Reasoning Engines."""

import os
import vertexai
from dotenv import load_dotenv
from vertexai.preview import reasoning_engines

from app.agent import root_agent

load_dotenv()

PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT", "qwiklabs-gcp-00-7ebdd20e5cf3")
REGION = os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1")

vertexai.init(project=PROJECT_ID, location=REGION)

remote_agent = reasoning_engines.ReasoningEngine.create(
    root_agent,
    requirements=[
        "google-adk>=2.15.0",
        "google-genai>=2.34.0",
        "mcp>=1.0.0",
        "pydantic>=2.10.0",
        "python-dotenv>=1.0.0",
        "certifi>=2024.0.0",
    ],
    display_name="Astrology & Tarot Agent (MCP Subagents)",
    description="Multi-agent astrology and tarot consultation system with custom local MCP and remote Tarot MCP subagents."
)

print(f"✅ Deployed successfully to Vertex AI Agent Engine! Resource Name: {remote_agent.resource_name}")
