"""Pytest configuration for Astrology & Tarot Agent tests."""

import os
import sys
import certifi

# Ensure app directory is importable
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# Ensure SSL certificates are properly located for remote MCP connections
os.environ["SSL_CERT_FILE"] = certifi.where()

# Auto-configure ADC for Vertex AI
try:
    import google.auth
    credentials, default_project = google.auth.default()
    if credentials:
        project = os.environ.get("GOOGLE_CLOUD_PROJECT") or default_project or "qwiklabs-gcp-00-7ebdd20e5cf3"
        os.environ["GOOGLE_CLOUD_PROJECT"] = project
        os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "True"
        if not os.environ.get("GOOGLE_CLOUD_LOCATION"):
            os.environ["GOOGLE_CLOUD_LOCATION"] = "us-central1"
except Exception:
    pass
