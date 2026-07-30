"""Test package for the ad-storyboard-planner skill.

Importing this package puts ``<repo>/scripts`` on ``sys.path`` so that both
``python3 -m unittest discover`` and pytest can import the skill modules.
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))
