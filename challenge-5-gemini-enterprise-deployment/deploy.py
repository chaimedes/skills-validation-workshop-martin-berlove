"""Deploy script for Academic Emperor History Agent to Vertex AI Reasoning Engines."""

import os
import vertexai
from dotenv import load_dotenv
from vertexai.preview import reasoning_engines
from vertexai.preview.reasoning_engines.templates.adk import AdkApp

from app.agent import root_agent

load_dotenv()

PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT", "qwiklabs-gcp-01-89aacc4f6353")
REGION = os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1")
STAGING_BUCKET = os.environ.get("STAGING_BUCKET", f"gs://{PROJECT_ID}-bucket")
if not STAGING_BUCKET.startswith("gs://"):
    STAGING_BUCKET = f"gs://{STAGING_BUCKET}"


def main():
    print(f"🚀 Initializing Vertex AI deployment to project: {PROJECT_ID} in region: {REGION}...")
    print(f"📦 Staging Bucket: {STAGING_BUCKET}")
    vertexai.init(project=PROJECT_ID, location=REGION, staging_bucket=STAGING_BUCKET)

    # Wrap the root agent in Vertex AI's native AdkApp template.
    # AdkApp implements streaming_agent_run_with_events, stream_query, and session management
    # natively required by Gemini Enterprise.
    app = AdkApp(
        agent=root_agent,
        env_vars={
            "GOOGLE_GENAI_USE_VERTEXAI": "True",
            "GOOGLE_CLOUD_PROJECT": PROJECT_ID,
            "GOOGLE_CLOUD_LOCATION": REGION,
            "GEMINI_MODEL": os.environ.get("GEMINI_MODEL", "gemini-2.5-flash"),
        },
    )

    remote_agent = reasoning_engines.ReasoningEngine.create(
        app,
        requirements=[
            "google-cloud-aiplatform[reasoningengine,adk]>=1.80.0",
            "google-adk>=2.15.0",
            "google-genai>=2.34.0",
            "pydantic>=2.10.0",
            "python-dotenv>=1.0.0",
            "cloudpickle>=3.0.0",
        ],
        display_name="Academic Emperor History Agent",
        description="Academic and analytical imperial history discussion agent backed by a Google Search research subagent.",
    )

    print(f"✅ Deployed successfully to Agent Platform (Vertex AI Reasoning Engines)!")
    print(f"📍 Resource Name: {remote_agent.resource_name}")


if __name__ == "__main__":
    main()
