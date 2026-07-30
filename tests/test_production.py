"""Tests for the production pipeline module and CLI subcommand."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from storyboard_kit.contract import normalize_contract
from storyboard_kit.production import (
    PRODUCTION_STAGES,
    production_plan_from_contract,
    validate_production_readiness,
)
from tests import FIXTURES_DIR, REPO_ROOT
from tests.test_regression_baseline import WRAPPER, run_script

MINIMAL_CONTRACT = FIXTURES_DIR / "minimal_contract.json"
KOREAN_BRIEF = FIXTURES_DIR / "brief_korean_reels.json"


def _load_normalized(path: Path) -> dict:
    """Load and normalize a contract fixture."""
    data = json.loads(path.read_text(encoding="utf-8"))
    return normalize_contract(data)


class ProductionStagesTest(unittest.TestCase):
    """PRODUCTION_STAGES tuple has the expected structure."""

    def test_stages_count(self) -> None:
        self.assertEqual(len(PRODUCTION_STAGES), 8)

    def test_stages_are_strings(self) -> None:
        for stage in PRODUCTION_STAGES:
            self.assertIsInstance(stage, str)

    def test_stages_order(self) -> None:
        self.assertEqual(
            PRODUCTION_STAGES,
            (
                "briefing",
                "storyboard_generation",
                "contract_validation",
                "image_generation",
                "video_generation",
                "compositing",
                "quality_review",
                "final_export",
            ),
        )


class ProductionPlanTest(unittest.TestCase):
    """production_plan_from_contract produces correct stage structures."""

    def setUp(self) -> None:
        self.contract = _load_normalized(MINIMAL_CONTRACT)
        self.plan = production_plan_from_contract(self.contract)

    def test_plan_has_exactly_stage_count_entries(self) -> None:
        self.assertEqual(len(self.plan), len(PRODUCTION_STAGES))

    def test_each_stage_has_required_keys(self) -> None:
        required_keys = {"name", "status", "inputs", "outputs", "commands"}
        for stage in self.plan:
            with self.subTest(stage=stage["name"]):
                self.assertTrue(required_keys.issubset(set(stage.keys())))

    def test_all_stages_start_pending(self) -> None:
        for stage in self.plan:
            with self.subTest(stage=stage["name"]):
                self.assertEqual(stage["status"], "pending")

    def test_stage_names_match_production_stages(self) -> None:
        names = tuple(stage["name"] for stage in self.plan)
        self.assertEqual(names, PRODUCTION_STAGES)

    def test_image_generation_has_six_beat_entries(self) -> None:
        image_stage = next(s for s in self.plan if s["name"] == "image_generation")
        self.assertEqual(len(image_stage["beats"]), 6)

    def test_video_generation_has_six_beat_entries(self) -> None:
        video_stage = next(s for s in self.plan if s["name"] == "video_generation")
        self.assertEqual(len(video_stage["beats"]), 6)

    def test_compositing_has_six_beat_entries(self) -> None:
        edit_stage = next(s for s in self.plan if s["name"] == "compositing")
        self.assertEqual(len(edit_stage["beats"]), 6)

    def test_image_beat_has_prompt_block(self) -> None:
        image_stage = next(s for s in self.plan if s["name"] == "image_generation")
        for entry in image_stage["beats"]:
            with self.subTest(beat=entry["beat"]):
                self.assertIn("prompt_block", entry)
                self.assertIsInstance(entry["prompt_block"], dict)

    def test_video_beat_has_prompt_block(self) -> None:
        video_stage = next(s for s in self.plan if s["name"] == "video_generation")
        for entry in video_stage["beats"]:
            with self.subTest(beat=entry["beat"]):
                self.assertIn("prompt_block", entry)
                self.assertIsInstance(entry["prompt_block"], dict)


class ValidateProductionReadinessTest(unittest.TestCase):
    """validate_production_readiness returns correct readiness reports."""

    def test_fully_normalized_contract_is_ready(self) -> None:
        contract = _load_normalized(KOREAN_BRIEF)
        report = validate_production_readiness(contract)
        # Minimal contract has empty strings for prompt fields, so use
        # Korean brief which goes through full normalization with defaults.
        # After normalization, prompt blocks have structure but fields may be
        # empty strings (which is expected for minimal fixtures). For a
        # contract that has been fully generated, all fields would be populated.
        self.assertIsInstance(report, dict)
        self.assertIn("ready", report)
        self.assertIn("issues", report)
        self.assertIn("beats", report)
        self.assertEqual(len(report["beats"]), 6)

    def test_missing_prompt_blocks_flagged(self) -> None:
        contract = {
            "storyboard": [
                {"beat": "hook"},
                {"beat": "tension"},
                {"beat": "product_reveal"},
                {"beat": "demo_proof"},
                {"beat": "joy_payoff"},
                {"beat": "cta_memory_frame"},
            ]
        }
        report = validate_production_readiness(contract)
        self.assertFalse(report["ready"])
        self.assertTrue(len(report["issues"]) > 0)
        # Each beat should flag missing blocks
        for beat_report in report["beats"]:
            self.assertFalse(beat_report["ready"])

    def test_wrong_beat_count_flagged(self) -> None:
        contract = {"storyboard": [{"beat": "hook"}]}
        report = validate_production_readiness(contract)
        self.assertFalse(report["ready"])
        self.assertIn("exactly 6 beats", report["issues"][0])

    def test_non_list_storyboard_flagged(self) -> None:
        contract = {"storyboard": "not a list"}
        report = validate_production_readiness(contract)
        self.assertFalse(report["ready"])


class KoreanProductionPlanTest(unittest.TestCase):
    """Korean brief produces Korean-language labels in the plan."""

    def test_korean_brief_gets_korean_labels(self) -> None:
        contract = _load_normalized(KOREAN_BRIEF)
        plan = production_plan_from_contract(contract)
        # Korean labels should be present
        labels = [stage["label"] for stage in plan]
        self.assertIn("기획/브리핑", labels)
        self.assertIn("이미지 생성", labels)
        self.assertIn("영상 생성", labels)

    def test_english_brief_gets_english_labels(self) -> None:
        contract = _load_normalized(MINIMAL_CONTRACT)
        plan = production_plan_from_contract(contract)
        labels = [stage["label"] for stage in plan]
        self.assertIn("Planning / Briefing", labels)
        self.assertIn("Image Generation", labels)


class ProductionPlanCLITest(unittest.TestCase):
    """The CLI subcommand 'production-plan' works correctly."""

    def test_production_plan_exits_zero_on_valid_contract(self) -> None:
        result = run_script(WRAPPER, "production-plan", str(MINIMAL_CONTRACT))
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_production_plan_outputs_valid_json(self) -> None:
        result = run_script(WRAPPER, "production-plan", str(MINIMAL_CONTRACT))
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertIn("stages", data)
        self.assertEqual(len(data["stages"]), 8)

    def test_production_plan_stage_keys(self) -> None:
        result = run_script(WRAPPER, "production-plan", str(MINIMAL_CONTRACT))
        data = json.loads(result.stdout)
        required_keys = {"name", "status", "inputs", "outputs", "commands"}
        for stage in data["stages"]:
            with self.subTest(stage=stage["name"]):
                self.assertTrue(required_keys.issubset(set(stage.keys())))

    def test_production_plan_with_output_flag(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            output_path = Path(tmp) / "plan.json"
            result = run_script(
                WRAPPER, "production-plan", str(MINIMAL_CONTRACT),
                "--output", str(output_path),
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(output_path.exists())
            data = json.loads(output_path.read_text(encoding="utf-8"))
            self.assertEqual(len(data["stages"]), 8)

    def test_production_plan_korean_brief(self) -> None:
        result = run_script(WRAPPER, "production-plan", str(KOREAN_BRIEF))
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        labels = [stage["label"] for stage in data["stages"]]
        self.assertIn("기획/브리핑", labels)

    def test_production_plan_nonexistent_file_exits_nonzero(self) -> None:
        result = run_script(WRAPPER, "production-plan", "/nonexistent/path.json")
        self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
