"""Pytest configuration for challenge-4 tests."""

import sys
from pathlib import Path

# Add project root and challenge-4 directory to sys.path
project_dir = Path(__file__).resolve().parent.parent
if str(project_dir) not in sys.path:
    sys.path.insert(0, str(project_dir))
