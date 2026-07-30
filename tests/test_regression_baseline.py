"""CLI-level regression tests for the two documented entry-point scripts.

These tests run the scripts as subprocesses on purpose: they must keep passing
across internal refactors, so they only depend on the documented command line,
the exit code, and the bytes written to stdout.

``fixtures/expected_minimal_normalized.json`` is generated output, never
hand-written. When a step intentionally adds an additive top-level block to the
contract, regenerate it with::

    python3 scripts/normalize_storyboard_contract.py \\
        tests/fixtures/minimal_contract.json \\
        --output tests/fixtures/expected_minimal_normalized.json

and review the resulting diff. The structural invariants that may never change
are asserted in code below, not in the fixture.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Dict, Optional

from tests import FIXTURES_DIR, REPO_ROOT

CANONICAL_BEATS = (
    "hook",
    "tension",
    "product_reveal",
    "demo_proof",
    "joy_payoff",
    "cta_memory_frame",
)

DEFAULT_30S = (
    ("hook", "0-3s", 3),
    ("tension", "3-7s", 4),
    ("product_reveal", "7-12s", 5),
    ("demo_proof", "12-20s", 8),
    ("joy_payoff", "20-26s", 6),
    ("cta_memory_frame", "26-30s", 4),
)

NORMALIZER = "scripts/normalize_storyboard_contract.py"
WRAPPER = "scripts/storyboard_json_wrapper.py"


def run_script(*args: str, env_overrides: Optional[Dict[str, str]] = None) -> subprocess.CompletedProcess:
    """Run a repo script from the repo root and capture its output.

    ``env_overrides``, when given, replaces every ``OPENCRAB_*`` variable so tests
    can assert credential handling without depending on the ambient environment.
    """
    env = None
    if env_overrides is not None:
        env = {key: value for key, value in os.environ.items() if not key.startswith("OPENCRAB_")}
        env.update(env_overrides)
    return subprocess.run(
        [sys.executable, *args],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
        env=env,
    )


def write_temp_json(directory: str, name: str, payload: object) -> Path:
    path = Path(directory) / name
    path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    return path


class GoldenOutputTest(unittest.TestCase):
    def setUp(self) -> None:
        self.minimal = FIXTURES_DIR / "minimal_contract.json"
        self.golden = FIXTURES_DIR / "expected_minimal_normalized.json"

    def test_normalizer_matches_golden_bytes(self) -> None:
        result = run_script(NORMALIZER, str(self.minimal))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, self.golden.read_text(encoding="utf-8"))

    def test_wrapper_validate_matches_golden_bytes(self) -> None:
        result = run_script(WRAPPER, "validate", str(self.minimal))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, self.golden.read_text(encoding="utf-8"))

    def test_golden_holds_the_six_beat_invariant(self) -> None:
        contract = json.loads(self.golden.read_text(encoding="utf-8"))
        storyboard = contract["storyboard"]
        self.assertEqual(len(storyboard), 6)
        self.assertEqual(tuple(beat["beat"] for beat in storyboard), CANONICAL_BEATS)
        for beat, (name, timecode, duration) in zip(storyboard, DEFAULT_30S):
            self.assertEqual(beat["beat"], name)
            self.assertEqual(beat["timecode"], timecode)
            self.assertEqual(beat["video_prompt_block"]["duration_sec"], duration)

    def test_golden_prompt_blocks_are_objects(self) -> None:
        contract = json.loads(self.golden.read_text(encoding="utf-8"))
        for beat in contract["storyboard"]:
            self.assertIsInstance(beat["image_prompt_block"], dict)
            self.assertIsInstance(beat["video_prompt_block"], dict)
            self.assertIsInstance(beat["edit_decision"], dict)
            for key in ("subject", "context", "composition", "lighting", "mood", "negative"):
                self.assertIn(key, beat["image_prompt_block"])
            for key in ("subject_motion", "camera_motion", "continuity", "duration_sec"):
                self.assertIn(key, beat["video_prompt_block"])
            for key in ("cut_in", "cut_out", "rhythm", "why_this_shot_next"):
                self.assertIn(key, beat["edit_decision"])

    def test_cta_single_action_stays_true(self) -> None:
        contract = json.loads(self.golden.read_text(encoding="utf-8"))
        self.assertIs(contract["cta"]["single_action"], True)


class WrapperCommandTest(unittest.TestCase):
    def test_build_task_succeeds(self) -> None:
        result = run_script(WRAPPER, "build-task", str(FIXTURES_DIR / "minimal_contract.json"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Return JSON only", result.stdout)
        self.assertIn("exactly 6 beat objects", result.stdout)

    def test_normalize_response_extracts_fenced_json(self) -> None:
        contract = json.loads((FIXTURES_DIR / "minimal_contract.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmp:
            response = Path(tmp) / "response.md"
            response.write_text(
                "Here you go.\n\n```json\n" + json.dumps(contract) + "\n```\n",
                encoding="utf-8",
            )
            result = run_script(WRAPPER, "normalize-response", str(response))
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(len(payload["storyboard"]), 6)


class NegativeCaseTest(unittest.TestCase):
    def assert_beat_count_rejected(self, count: int) -> None:
        payload = {"storyboard": [{"beat": name} for name in CANONICAL_BEATS[:count]]}
        while len(payload["storyboard"]) < count:
            payload["storyboard"].append({"beat": "extra"})
        with tempfile.TemporaryDirectory() as tmp:
            path = write_temp_json(tmp, "contract.json", payload)
            result = run_script(NORMALIZER, str(path))
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("exactly 6 beats", result.stderr)

    def test_five_beats_fails(self) -> None:
        self.assert_beat_count_rejected(5)

    def test_seven_beats_fails(self) -> None:
        self.assert_beat_count_rejected(7)

    def test_non_list_storyboard_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write_temp_json(tmp, "contract.json", {"storyboard": {"beat": "hook"}})
            result = run_script(NORMALIZER, str(path))
        self.assertEqual(result.returncode, 1)
        self.assertIn("storyboard must be a list", result.stderr)

    def test_malformed_json_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "broken.json"
            path.write_text("{not json", encoding="utf-8")
            result = run_script(NORMALIZER, str(path))
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(result.stderr.strip())

    def test_missing_input_file_fails(self) -> None:
        result = run_script(NORMALIZER, "tests/fixtures/does_not_exist.json")
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(result.stderr.strip())


if __name__ == "__main__":
    unittest.main()
