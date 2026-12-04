import vertexai
from vertexai.preview import reasoning_engines
from app.agent import root_agent

PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT", "qwiklabs-gcp-01-89aacc4f6353")
REGION = "us-central1"

vertexai.init(project=PROJECT_ID, location=REGION)

remote_agent = reasoning_engines.ReasoningEngine.create(
    root_agent,
    requirements=[
        "google-adk>=2.15.0",
        "pydantic>=2.10.0",
        "requests>=2.31.0",
        "python-dotenv>=1.0.0",
    ],
    display_name="Weather Prediction Agent",
    description="Multi-agent weather prediction system with research, validation, refinement, and review workflow."
)

print(f"✅ Deployed successfully! Resource Name: {remote_agent.resource_name}")
