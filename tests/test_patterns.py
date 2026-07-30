"""Pattern registry integrity, guardrail, and docs-drift tests."""

from __future__ import annotations

import json
import unittest

from storyboard_kit.contract import normalize_contract
from storyboard_kit.patterns import (
    CLAIM_RISK_LEVELS,
    DEFAULT_REGISTRY_PATH,
    JOY_MECHANISMS,
    all_patterns,
    check_pattern_fit,
    get_pattern,
    load_registry,
)
from storyboard_kit.platforms import PLATFORM_PROFILES
from storyboard_kit.runtime import BEAT_NAMES, RUNTIME_PRESETS
from tests import REPO_ROOT

REQUIRED_FIELDS = (
    "id",
    "display_name",
    "source_family",
    "joy_mechanisms",
    "platform_fit",
    "runtime_fit",
    "claim_risk_allowed",
    "guardrails",
    "misuse_guard",
)

NEW_PATTERNS = (
    "ugc_creator_format",
    "ai_generated_surrealism",
    "interactive_choice_ad",
    "asmr_sensory_focus",
    "platform_native_duet_reply",
    "micro_series_cliffhanger",
    "stop_motion_object_theater",
    "livestream_commerce_cutdown",
)

LEGACY_PATTERNS = (
    "delightful_twist_demo",
    "surreal_product_metaphor",
    "cultural_participation",
    "proof_experiment",
    "story_first_branded_film",
    "problem_relief",
    "absurd_product_demo",
    "genre_parody_longform",
    "meta_ad_about_ad",
    "meme_collision",
    "static_product_hero",
    "b2b_authority_relief",
    "branded_utility",
)


class RegistryShapeTest(unittest.TestCase):
    def test_registry_parses(self) -> None:
        registry = load_registry()
        self.assertEqual(registry["version"], 1)
        self.assertTrue(registry["patterns"])

    def test_registry_is_valid_json_on_disk(self) -> None:
        json.loads(DEFAULT_REGISTRY_PATH.read_text(encoding="utf-8"))

    def test_ids_are_unique(self) -> None:
        ids = [pattern["id"] for pattern in all_patterns()]
        self.assertEqual(len(ids), len(set(ids)))

    def test_every_pattern_has_the_required_fields(self) -> None:
        for pattern in all_patterns():
            with self.subTest(pattern=pattern.get("id")):
                for field in REQUIRED_FIELDS:
                    self.assertIn(field, pattern)

    def test_joy_mechanisms_are_documented(self) -> None:
        for pattern in all_patterns():
            with self.subTest(pattern=pattern["id"]):
                self.assertTrue(pattern["joy_mechanisms"])
                for mechanism in pattern["joy_mechanisms"]:
                    self.assertIn(mechanism, JOY_MECHANISMS)

    def test_platform_fit_ids_exist(self) -> None:
        for pattern in all_patterns():
            with self.subTest(pattern=pattern["id"]):
                self.assertTrue(pattern["platform_fit"])
                for platform_id in pattern["platform_fit"]:
                    self.assertIn(platform_id, PLATFORM_PROFILES)

    def test_runtime_fit_values_are_presets(self) -> None:
        for pattern in all_patterns():
            with self.subTest(pattern=pattern["id"]):
                self.assertTrue(pattern["runtime_fit"])
                for runtime_sec in pattern["runtime_fit"]:
                    self.assertIn(runtime_sec, RUNTIME_PRESETS)

    def test_claim_risk_and_source_family_are_valid(self) -> None:
        for pattern in all_patterns():
            with self.subTest(pattern=pattern["id"]):
                self.assertIn(pattern["claim_risk_allowed"], CLAIM_RISK_LEVELS)
                self.assertIn(pattern["source_family"], ("award", "dolphiners", "hybrid"))

    def test_every_pattern_has_non_empty_guardrails(self) -> None:
        for pattern in all_patterns():
            with self.subTest(pattern=pattern["id"]):
                self.assertTrue(pattern["guardrails"])
                for guardrail in pattern["guardrails"]:
                    self.assertTrue(guardrail.strip())
                self.assertTrue(pattern["misuse_guard"].strip())

    def test_legacy_and_new_patterns_are_all_present(self) -> None:
        ids = {pattern["id"] for pattern in all_patterns()}
        for pattern_id in LEGACY_PATTERNS + NEW_PATTERNS:
            with self.subTest(pattern=pattern_id):
                self.assertIn(pattern_id, ids)


class GuardrailContentTest(unittest.TestCase):
    def guardrail_text(self, pattern_id: str) -> str:
        pattern = get_pattern(pattern_id)
        assert pattern is not None
        return " ".join(pattern["guardrails"] + [pattern["misuse_guard"]]).lower()

    def test_proof_experiment_forbids_invented_proof(self) -> None:
        self.assertIn("do not invent proof", self.guardrail_text("proof_experiment"))

    def test_ugc_forbids_fabricated_testimonial(self) -> None:
        text = self.guardrail_text("ugc_creator_format")
        self.assertIn("testimonial", text)
        self.assertIn("fabricated", text)

    def test_ai_pattern_requires_synthetic_disclosure(self) -> None:
        text = self.guardrail_text("ai_generated_surrealism")
        self.assertIn("synthetic", text)
        self.assertIn("likeness", text)

    def test_interactive_pattern_preserves_single_action(self) -> None:
        text = self.guardrail_text("interactive_choice_ad")
        self.assertIn("single_action", text)
        self.assertIn("one action", text)

    def test_micro_series_requires_the_series_block(self) -> None:
        self.assertIn("series block", self.guardrail_text("micro_series_cliffhanger"))

    def test_interactive_pattern_keeps_six_beats(self) -> None:
        self.assertIn("six beats", self.guardrail_text("interactive_choice_ad"))


class FitCheckTest(unittest.TestCase):
    def test_unknown_pattern_warns_without_raising(self) -> None:
        notes = check_pattern_fit("not_a_real_pattern")
        self.assertTrue(notes)
        self.assertIn("not in references/patterns.json", notes[0])

    def test_good_fit_produces_no_warnings(self) -> None:
        notes = check_pattern_fit("delightful_twist_demo", platform="tiktok", runtime_sec=15, claim_risk="low")
        self.assertEqual(notes, [])

    def test_platform_mismatch_warns(self) -> None:
        notes = check_pattern_fit("story_first_branded_film", platform="tiktok", runtime_sec=60)
        self.assertTrue(any("platform" in note for note in notes))

    def test_runtime_mismatch_warns(self) -> None:
        notes = check_pattern_fit("story_first_branded_film", platform="youtube_in_stream", runtime_sec=15)
        self.assertTrue(any("runtimes" in note for note in notes))

    def test_claim_risk_above_allowance_warns(self) -> None:
        notes = check_pattern_fit("delightful_twist_demo", platform="tiktok", runtime_sec=15, claim_risk="high")
        self.assertTrue(any("claim risk" in note for note in notes))

    def test_empty_pattern_id_is_silent(self) -> None:
        self.assertEqual(check_pattern_fit(None), [])
        self.assertEqual(check_pattern_fit(""), [])


class ContractIntegrationTest(unittest.TestCase):
    def build(self, primary: str, **intake: object) -> dict:
        return {
            "intake": dict(intake),
            "selected_pattern": {"primary": primary},
            "storyboard": [{"beat": name} for name in BEAT_NAMES],
        }

    def test_guardrails_land_in_registry_notes(self) -> None:
        contract = normalize_contract(self.build("ugc_creator_format", platform="tiktok", runtime_sec=15))
        notes = " ".join(contract["selected_pattern"]["registry_notes"]).lower()
        self.assertIn("testimonial", notes)

    def test_unknown_pattern_is_recorded_not_rejected(self) -> None:
        contract = normalize_contract(self.build("invented_pattern", platform="tiktok", runtime_sec=15))
        self.assertEqual(len(contract["storyboard"]), 6)
        notes = " ".join(contract["selected_pattern"]["registry_notes"])
        self.assertIn("invented_pattern", notes)

    def test_no_pattern_selected_yields_empty_notes(self) -> None:
        contract = normalize_contract(
            {"intake": {"runtime_sec": 30}, "storyboard": [{"beat": name} for name in BEAT_NAMES]}
        )
        self.assertEqual(contract["selected_pattern"]["registry_notes"], [])


class DocsDriftTest(unittest.TestCase):
    def test_every_registry_id_appears_in_the_pattern_matrix_doc(self) -> None:
        doc = (REPO_ROOT / "references" / "pattern-matrix.md").read_text(encoding="utf-8")
        for pattern in all_patterns():
            with self.subTest(pattern=pattern["id"]):
                self.assertIn(pattern["id"], doc)

    def test_corpus_numbers_are_preserved(self) -> None:
        doc = (REPO_ROOT / "references" / "pattern-matrix.md").read_text(encoding="utf-8")
        for number in ("2,052", "1,890", "162", "345"):
            self.assertIn(number, doc)


if __name__ == "__main__":
    unittest.main()
