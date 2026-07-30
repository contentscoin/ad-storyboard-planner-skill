#!/usr/bin/env python3
"""Single aggregate verification command for this repository.

Run ``python3 scripts/run_checks.py`` from anywhere. It needs no third-party
packages: every check is implemented with the standard library so verification
never depends on a package index being reachable.

Exit codes: ``0`` all checks passed, ``1`` at least one check failed.
"""

from __future__ import annotations

import compileall
import io
import contextlib
import sys
import unittest
from pathlib import Path
from typing import Callable, List, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
TESTS_DIR = REPO_ROOT / "tests"

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))


def check_compile() -> Tuple[bool, str]:
    """Byte-compile every module under scripts/ to catch syntax errors early."""
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        ok = compileall.compile_dir(str(SCRIPTS_DIR), quiet=1, force=True)
    detail = "scripts/ compiles cleanly" if ok else buffer.getvalue().strip()
    return bool(ok), detail


def check_unit_tests() -> Tuple[bool, str]:
    """Discover and run the stdlib unittest suite from the repo root."""
    loader = unittest.TestLoader()
    suite = loader.discover(start_dir=str(TESTS_DIR), top_level_dir=str(REPO_ROOT))
    stream = io.StringIO()
    runner = unittest.TextTestRunner(stream=stream, verbosity=1)
    result = runner.run(suite)
    detail = "{} tests, {} failures, {} errors, {} skipped".format(
        result.testsRun,
        len(result.failures),
        len(result.errors),
        len(result.skipped),
    )
    if not result.wasSuccessful():
        detail = detail + "\n" + stream.getvalue().strip()
    return result.wasSuccessful(), detail


def check_skill_front_matter() -> Tuple[bool, str]:
    """SKILL.md must keep a ``---``-delimited front matter block with name/description.

    Deliberately line-based: pyyaml is not available in the verification runtime.
    """
    path = REPO_ROOT / "SKILL.md"
    if not path.is_file():
        return False, "SKILL.md is missing"
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        return False, "SKILL.md must start with a '---' front matter fence"
    try:
        closing = lines.index("---", 1)
    except ValueError:
        return False, "SKILL.md front matter is not closed with '---'"
    block = lines[1:closing]
    keys = [line.split(":", 1)[0].strip() for line in block if ":" in line and not line.startswith((" ", "\t", "-"))]
    missing = [key for key in ("name", "description") if key not in keys]
    if missing:
        return False, "SKILL.md front matter is missing keys: " + ", ".join(missing)
    name_line = next(line for line in block if line.startswith("name:"))
    if name_line.split(":", 1)[1].strip() != "ad-storyboard-planner":
        return False, "SKILL.md front matter 'name' must stay 'ad-storyboard-planner'"
    return True, "front matter has name + description across {} lines".format(len(block))


CHECKS: List[Tuple[str, Callable[[], Tuple[bool, str]]]] = [
    ("compile scripts", check_compile),
    ("skill front matter", check_skill_front_matter),
    ("unit tests", check_unit_tests),
]


def main() -> int:
    failures = 0
    for name, check in CHECKS:
        try:
            ok, detail = check()
        except Exception as exc:  # noqa: BLE001 - a crashing check is a failing check
            ok, detail = False, "{}: {}".format(type(exc).__name__, exc)
        status = "PASS" if ok else "FAIL"
        print("[{}] {} - {}".format(status, name, detail))
        if not ok:
            failures += 1
    total = len(CHECKS)
    print("\n{}/{} checks passed".format(total - failures, total))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
