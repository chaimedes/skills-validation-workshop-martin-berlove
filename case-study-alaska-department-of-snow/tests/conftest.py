"""Pytest configuration for Department of Snow Assistant."""

import sys
from pathlib import Path

# Add project root and workspace root to sys.path
proj_dir = Path(__file__).resolve().parent.parent
workspace_dir = proj_dir.parent

for d in (str(proj_dir), str(workspace_dir)):
    if d not in sys.path:
        sys.path.insert(0, d)
