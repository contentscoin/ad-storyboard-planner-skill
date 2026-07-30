"""Tests for the harness pipeline orchestrator."""

from __future__ import annotations

import copy
import json
import tempfile
import unittest
from pathlib import Path
from typing import Any, Dict, List

from tests import FIXTURES_DIR, REPO_ROOT
from tests.test_regression_baseline import WRAPPER, run_script, write_temp_json

from storyboard_kit.contract import normalize_contract
from storyboard_kit.harness import (
    HARNESS_STAGES,
    harness_summary,
    run_harness,
)


def _load_fixture(name: str) -> Dict[str, Any]:
    path = FIXTURES_DIR / name
    return json.loads(path.read_text(encoding="utf-8"))


def _normalized_korean_brief() -> Dict[str, Any]:
    """Load and normalize the Korean Reels brief for full-pass testing."""
    brief = _load_fixture("brief_korean_reels.json")
    return normalize_contract(copy.deepcopy(brief))


class RunHarnessFullPassTest(unittest.TestCase):
    """run_harness on a fully valid normalized brief passes all stages."""

    def test_all_stages_pass_on_normalized_contract(self) -> None:
        contract = _normalized_korean_brief()
        results = run_harness(contract)
        self.assertEqual(len(results), len(HARNESS_STAGES))
        for result in results:
            self.assertTrue(
                result["passed"],
                "stage {} failed: {}".format(result["stage"], result["detail"]),
            )


class RunHarnessIntakeFailureTest(unittest.TestCase):
    """run_harness on a brief missing intake fields fails at intake_parse."""

    def test_missing_product_and_audience(self) -> None:
        brief = _load_fixture("brief_harness_incomplete.json")
        results = run_harness(brief)
        intake_result = results[0]
        self.assertEqual(intake_result["stage"], "intake_parse")
        self.assertFalse(intake_result["passed"])
        self.assertIn("product", intake_result["detail"])
        self.assertIn("audience", intake_result["detail"])


class RunHarnessBeatCountTest(unittest.TestCase):
    """run_harness on a contract with wrong beat count fails at beat_generation."""

    def test_five_beats_fail(self) -> None:
        brief = _load_fixture("brief_korean_reels.json")
        brief["storyboard"] = brief["storyboard"][:5]
        results = run_harness(brief)
        beat_result = next(r for r in results if r["stage"] == "beat_generation")
        self.assertFalse(beat_result["passed"])
        self.assertIn("5", beat_result["detail"])


class RunHarnessProductionHandoffTest(unittest.TestCase):
    """run_harness on a contract with string prompt blocks fails at production_handoff."""

    def test_string_prompt_blocks_fail(self) -> None:
        contract = _normalized_korean_brief()
        # Replace prompt blocks with strings
        for beat in contract["storyboard"]:
            beat["image_prompt_block"] = "a string prompt"
            beat["video_prompt_block"] = "another string"
            beat["edit_decision"] = "yet another"
        results = run_harness(contract)
        handoff_result = next(r for r in results if r["stage"] == "production_handoff")
        self.assertFalse(handoff_result["passed"])
        self.assertIn("string", handoff_result["detail"])


class RunHarnessQualityGateTest(unittest.TestCase):
    """run_harness on a contract with quality gates below minimum fails."""

    def test_low_scores_fail(self) -> None:
        contract = _normalized_korean_brief()
        contract["quality_gates"] = {
            "product_clarity": 2,
            "brand_linkage": 2,
            "attention": 1,
            "action_clarity": 1,
            "claim_safety": "fail",
            "reference_distance": "fail",
        }
        results = run_harness(contract)
        gate_result = next(r for r in results if r["stage"] == "quality_gate_check")
        self.assertFalse(gate_result["passed"])
        self.assertIn("product_clarity", gate_result["detail"])


class HarnessSummaryKoreanTest(unittest.TestCase):
    """harness_summary produces Korean output for Korean briefs."""

    def test_korean_summary(self) -> None:
        results = [
            {"stage": "intake_parse", "passed": True, "detail": "ok", "warnings": []},
            {"stage": "pattern_validation", "passed": False, "detail": "missing", "warnings": []},
        ]
        summary = harness_summary(results, korean=True)
        self.assertIn("하네스", summary)
        self.assertIn("통과", summary)
        self.assertIn("실패", summary)

    def test_english_summary(self) -> None:
        results = [
            {"stage": "intake_parse", "passed": True, "detail": "ok", "warnings": []},
        ]
        summary = harness_summary(results, korean=False)
        self.assertIn("PASS", summary)
        self.assertIn("Harness", summary)


class CLIRunHarnessTest(unittest.TestCase):
    """CLI 'run-harness' subcommand integration tests."""

    def test_minimal_contract_exits_zero(self) -> None:
        result = run_script(WRAPPER, "run-harness", str(FIXTURES_DIR / "minimal_contract.json"))
        self.assertEqual(result.returncode, 0, result.stderr)
        output = json.loads(result.stdout)
        self.assertIn("stages", output)
        self.assertIn("summary", output)
        self.assertIn("all_passed", output)
        self.assertTrue(output["all_passed"])
        self.assertEqual(len(output["stages"]), 6)

    def test_incomplete_brief_exits_one(self) -> None:
        result = run_script(WRAPPER, "run-harness", str(FIXTURES_DIR / "brief_harness_incomplete.json"))
        self.assertEqual(result.returncode, 1, result.stderr)
        output = json.loads(result.stdout)
        self.assertFalse(output["all_passed"])

    def test_five_beat_contract_exits_one(self) -> None:
        payload = {
            "intake": {
                "product": "test",
                "category": "tech",
                "audience": "all",
                "platform": "reels",
                "runtime_sec": 30,
                "desired_joy": "surprise",
            },
            "selected_pattern": {"primary": "delightful_twist_demo"},
            "storyboard": [{"beat": "hook"} for _ in range(5)],
        }
        with tempfile.TemporaryDirectory() as tmp:
            path = write_temp_json(tmp, "five_beats.json", payload)
            result = run_script(WRAPPER, "run-harness", str(path))
        self.assertEqual(result.returncode, 1, result.stderr)
        output = json.loads(result.stdout)
        self.assertFalse(output["all_passed"])


if __name__ == "__main__":
    unittest.main()
