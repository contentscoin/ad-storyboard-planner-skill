"""Shared internationalisation helpers for the storyboard skill.

This module is the single source of truth for language-detection utilities.
All other modules must import from here rather than duplicating the logic.
"""

from __future__ import annotations

from typing import Any, Dict


def looks_korean(value: object) -> bool:
    """True when a string contains any Hangul syllable or Jamo codepoint.

    Checks Unicode ranges:
    - AC00-D7A3: Hangul Syllables
    - 1100-11FF: Hangul Jamo
    - 3130-318F: Hangul Compatibility Jamo
    """
    if not isinstance(value, str):
        return False
    for char in value:
        code = ord(char)
        if 0xAC00 <= code <= 0xD7A3 or 0x1100 <= code <= 0x11FF or 0x3130 <= code <= 0x318F:
            return True
    return False


def brief_is_korean(brief: Dict[str, Any]) -> bool:
    """Detect Korean content in a brief via the language field or intake values.

    Checks the top-level ``language`` field first, then inspects intake values
    for Hangul characters.
    """
    language = brief.get("language")
    if language in ("ko", "kr", "korean"):
        return True
    intake = brief.get("intake")
    if isinstance(intake, dict):
        for value in intake.values():
            if looks_korean(value):
                return True
    return False
