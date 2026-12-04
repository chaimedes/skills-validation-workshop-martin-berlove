"""Pytest configuration and path setup."""

import sys
from pathlib import Path

# Add challenge directory to sys.path
CHALLENGE_DIR = Path(__file__).resolve().parent.parent
if str(CHALLENGE_DIR) not in sys.path:
    sys.path.insert(0, str(CHALLENGE_DIR))
