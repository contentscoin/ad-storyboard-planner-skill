"""Small value-coercion helpers used while normalizing loose model output."""

from __future__ import annotations

from typing import Any, Dict

from .errors import ContractError


def as_dict(value: Any, field: str) -> Dict[str, Any]:
    """Coerce a loosely-typed prompt block into a dict, or fail loudly."""
    if isinstance(value, dict):
        return value
    if isinstance(value, str) and value.strip():
        return {"subject": value.strip()} if field == "image_prompt_block" else {}
    if value in (None, ""):
        return {}
    raise ContractError("{} must be an object, not {}".format(field, type(value).__name__))


def ensure_str(data: Dict[str, Any], key: str, default: str = "") -> None:
    """Force ``data[key]`` to be a string, substituting ``default`` for None."""
    value = data.get(key, default)
    if value is None:
        value = default
    if not isinstance(value, str):
        value = str(value)
    data[key] = value


def ensure_int(data: Dict[str, Any], key: str, default: int) -> None:
    """Force ``data[key]`` to be an int, substituting ``default`` when unparseable."""
    try:
        data[key] = int(data.get(key, default))
    except (TypeError, ValueError):
        data[key] = default
