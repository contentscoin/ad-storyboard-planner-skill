"""Platform profile resolution and contract integration tests."""

from __future__ import annotations

import unittest

from storyboard_kit.contract import normalize_contract
from storyboard_kit.platforms import ALIASES, PLATFORM_PROFILES, REQUIRED_PROFILE_KEYS, resolve_platform
from storyboard_kit.runtime import BEAT_NAMES, RUNTIME_PRESETS


def minimal(**intake: object) -> dict:
    return {
        "intake": dict(intake),
        "storyboard": [{"beat": name} for name in BEAT_NAMES],
    }


class ProfileShapeTest(unittest.TestCase):
    def test_every_profile_has_all_required_keys(self) -> None:
        for profile_id, profile in PLATFORM_PROFILES.items():
            with self.subTest(platform=profile_id):
                for key in REQUIRED_PROFILE_KEYS:
                    self.assertIn(key, profile)

    def test_recommended_runtimes_are_known_presets(self) -> None:
        for profile_id, profile in PLATFORM_PROFILES.items():
            with self.subTest(platform=profile_id):
                self.assertTrue(profile["recommended_runtime_sec"])
                for runtime_sec in profile["recommended_runtime_sec"]:
                    self.assertIn(runtime_sec, RUNTIME_PRESETS)

    def test_sound_default_is_on_or_off(self) -> None:
        for profile_id, profile in PLATFORM_PROFILES.items():
            with self.subTest(platform=profile_id):
                self.assertIn(profile["sound_default"], ("on", "off"))

    def test_korean_text_note_is_preserved(self) -> None:
        for profile_id, profile in PLATFORM_PROFILES.items():
            with self.subTest(platform=profile_id):
                self.assertIn("Korean", profile["text_render_note"])

    def test_generic_profile_exists(self) -> None:
        self.assertIn("generic", PLATFORM_PROFILES)


class AliasTest(unittest.TestCase):
    def test_every_alias_maps_to_an_existing_profile(self) -> None:
        for alias, profile_id in ALIASES.items():
            with self.subTest(alias=alias):
                self.assertIn(profile_id, PLATFORM_PROFILES)

    def test_korean_and_english_reels_aliases_agree(self) -> None:
        korean_id, korean_profile, _ = resolve_platform("릴스")
        english_id, english_profile, _ = resolve_platform("reels")
        self.assertEqual(korean_id, english_id)
        self.assertEqual(korean_profile["aspect_ratio"], "9:16")
        self.assertEqual(english_profile["aspect_ratio"], "9:16")

    def test_aliases_are_case_and_whitespace_insensitive(self) -> None:
        profile_id, _, warnings = resolve_platform("  TikTok  ")
        self.assertEqual(profile_id, "tiktok")
        self.assertEqual(warnings, [])

    def test_unknown_platform_falls_back_to_generic_with_warning(self) -> None:
        profile_id, profile, warnings = resolve_platform("billboard-in-space")
        self.assertEqual(profile_id, "generic")
        self.assertIs(profile, PLATFORM_PROFILES["generic"])
        self.assertTrue(warnings)

    def test_missing_platform_falls_back_to_generic_with_warning(self) -> None:
        for value in (None, ""):
            with self.subTest(value=value):
                profile_id, _, warnings = resolve_platform(value)
                self.assertEqual(profile_id, "generic")
                self.assertTrue(warnings)


class ContractPlatformTest(unittest.TestCase):
    def test_aspect_ratio_is_filled_from_the_profile(self) -> None:
        contract = normalize_contract(minimal(platform="쇼츠", runtime_sec=30))
        self.assertEqual(contract["intake"]["aspect_ratio"], "9:16")
        self.assertEqual(contract["platform_profile"]["platform_id"], "youtube_shorts")

    def test_explicit_aspect_ratio_is_not_overwritten(self) -> None:
        contract = normalize_contract(minimal(platform="reels", runtime_sec=30, aspect_ratio="1:1"))
        self.assertEqual(contract["intake"]["aspect_ratio"], "1:1")

    def test_in_stream_profile_uses_16_9(self) -> None:
        contract = normalize_contract(minimal(platform="youtube", runtime_sec=60))
        self.assertEqual(contract["intake"]["aspect_ratio"], "16:9")

    def test_overlong_runtime_warns_but_still_normalizes(self) -> None:
        contract = normalize_contract(minimal(platform="tiktok", runtime_sec=90))
        notes = contract["platform_profile"]["notes"]
        self.assertTrue(any("exceeds" in note for note in notes))
        self.assertEqual(len(contract["storyboard"]), 6)

    def test_overlong_runtime_exits_zero_through_the_cli(self) -> None:
        import json
        import tempfile
        from pathlib import Path

        from tests.test_regression_baseline import NORMALIZER, run_script

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "brief.json"
            path.write_text(json.dumps(minimal(platform="tiktok", runtime_sec=60)), encoding="utf-8")
            result = run_script(NORMALIZER, str(path))
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_platform_block_carries_the_profile_fields(self) -> None:
        contract = normalize_contract(minimal(platform="meta_feed", runtime_sec=15))
        block = contract["platform_profile"]
        for key in REQUIRED_PROFILE_KEYS:
            self.assertIn(key, block)
        self.assertEqual(block["sound_default"], "off")


if __name__ == "__main__":
    unittest.main()
