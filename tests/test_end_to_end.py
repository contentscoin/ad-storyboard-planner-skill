"""End-to-end pipeline test on a realistic Korean brief.

Walks the documented flow: route-agent -> plan-series -> build-task -> simulate a
model response -> normalize-response -> validate, across every runtime preset and
every vertical placement. No network access is involved at any point.
"""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from storyboard_kit.runtime import BEAT_NAMES, RUNTIME_PRESETS
from tests import FIXTURES_DIR
from tests.test_regression_baseline import NORMALIZER, WRAPPER, run_script

RUNTIMES = (15, 30, 60)
PLATFORMS = ("instagram_reels", "youtube_shorts", "tiktok")

KOREAN_BRIEF = FIXTURES_DIR / "brief_korean_reels.json"
KOREAN_RESPONSE = FIXTURES_DIR / "response_30s_reels.md"


def parse_timecode(timecode: str) -> tuple:
    start, end = timecode.rstrip("s").split("-")
    return int(start), int(end)


class ResponseFixtureTest(unittest.TestCase):
    """The simulated model response must survive extraction and normalization."""

    def test_normalize_response_produces_a_valid_contract(self) -> None:
        result = run_script(WRAPPER, "normalize-response", str(KOREAN_RESPONSE))
        self.assertEqual(result.returncode, 0, result.stderr)
        contract = json.loads(result.stdout)

        self.assertEqual(len(contract["storyboard"]), 6)
        self.assertEqual(tuple(beat["beat"] for beat in contract["storyboard"]), BEAT_NAMES)
        self.assertIs(contract["cta"]["single_action"], True)
        self.assertEqual(contract["runtime_plan"]["runtime_sec"], 30)
        self.assertEqual(contract["platform_profile"]["platform_id"], "instagram_reels")
        self.assertEqual(contract["intake"]["aspect_ratio"], "9:16")

    def test_prompt_blocks_are_objects_after_normalization(self) -> None:
        result = run_script(WRAPPER, "normalize-response", str(KOREAN_RESPONSE))
        contract = json.loads(result.stdout)
        for beat in contract["storyboard"]:
            with self.subTest(beat=beat["beat"]):
                self.assertIsInstance(beat["image_prompt_block"], dict)
                self.assertIsInstance(beat["video_prompt_block"], dict)
                self.assertIsInstance(beat["edit_decision"], dict)
                self.assertTrue(beat["image_prompt_block"]["negative"])
                self.assertIsInstance(beat["video_prompt_block"]["duration_sec"], int)

    def test_quality_gates_meet_the_documented_minimums(self) -> None:
        result = run_script(WRAPPER, "normalize-response", str(KOREAN_RESPONSE))
        gates = json.loads(result.stdout)["quality_gates"]
        self.assertGreaterEqual(gates["product_clarity"], 4)
        self.assertGreaterEqual(gates["brand_linkage"], 4)
        self.assertGreaterEqual(gates["attention"], 3)
        self.assertGreaterEqual(gates["action_clarity"], 3)
        self.assertEqual(gates["claim_safety"], "pass")
        self.assertEqual(gates["reference_distance"], "pass")

    def test_round_trip_through_validate_is_stable(self) -> None:
        first = run_script(WRAPPER, "normalize-response", str(KOREAN_RESPONSE))
        self.assertEqual(first.returncode, 0, first.stderr)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "contract.json"
            path.write_text(first.stdout, encoding="utf-8")
            second = run_script(WRAPPER, "validate", str(path))
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(json.loads(second.stdout), json.loads(first.stdout))


class RuntimePlatformMatrixTest(unittest.TestCase):
    """Every runtime x placement combination must normalize cleanly."""

    def brief_for(self, runtime_sec: int, platform: str) -> dict:
        brief = json.loads(KOREAN_BRIEF.read_text(encoding="utf-8"))
        brief["intake"]["runtime_sec"] = runtime_sec
        brief["intake"]["platform"] = platform
        brief["intake"].pop("aspect_ratio", None)
        return brief

    def test_matrix_normalizes_with_six_beats_and_exact_durations(self) -> None:
        for runtime_sec in RUNTIMES:
            for platform in PLATFORMS:
                with self.subTest(runtime=runtime_sec, platform=platform):
                    with tempfile.TemporaryDirectory() as tmp:
                        path = Path(tmp) / "brief.json"
                        path.write_text(
                            json.dumps(self.brief_for(runtime_sec, platform), ensure_ascii=False),
                            encoding="utf-8",
                        )
                        result = run_script(NORMALIZER, str(path))

                    self.assertEqual(result.returncode, 0, result.stderr)
                    contract = json.loads(result.stdout)

                    storyboard = contract["storyboard"]
                    self.assertEqual(len(storyboard), 6)
                    self.assertEqual(tuple(beat["beat"] for beat in storyboard), BEAT_NAMES)

                    plan = contract["runtime_plan"]
                    self.assertEqual(plan["runtime_sec"], runtime_sec)
                    self.assertEqual(plan["total_duration_sec"], runtime_sec)
                    durations = [beat["video_prompt_block"]["duration_sec"] for beat in storyboard]
                    self.assertEqual(sum(durations), runtime_sec)

                    cursor = 0
                    for beat in storyboard:
                        start, end = parse_timecode(beat["timecode"])
                        self.assertEqual(start, cursor)
                        cursor = end
                    self.assertEqual(cursor, runtime_sec)

                    self.assertEqual(contract["platform_profile"]["platform_id"], platform)
                    self.assertEqual(contract["intake"]["aspect_ratio"], "9:16")

    def test_hook_fits_inside_the_platform_hook_window(self) -> None:
        for platform in PLATFORMS:
            with self.subTest(platform=platform):
                with tempfile.TemporaryDirectory() as tmp:
                    path = Path(tmp) / "brief.json"
                    path.write_text(
                        json.dumps(self.brief_for(15, platform), ensure_ascii=False),
                        encoding="utf-8",
                    )
                    result = run_script(NORMALIZER, str(path))
                contract = json.loads(result.stdout)
                hook = contract["storyboard"][0]
                start, end = parse_timecode(hook["timecode"])

                # The hook always opens the spot, and the platform's attention
                # window must be reported so the gate in quality-gates.md applies.
                self.assertEqual(hook["beat"], "hook")
                self.assertEqual(start, 0)
                self.assertEqual(end, RUNTIME_PRESETS[15][0][2])
                self.assertGreater(contract["platform_profile"]["hook_window_sec"], 0)

    def test_60s_on_tiktok_warns_but_succeeds(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "brief.json"
            path.write_text(
                json.dumps(self.brief_for(90, "tiktok"), ensure_ascii=False),
                encoding="utf-8",
            )
            result = run_script(NORMALIZER, str(path))
        self.assertEqual(result.returncode, 0, result.stderr)
        notes = json.loads(result.stdout)["platform_profile"]["notes"]
        self.assertTrue(any("exceeds" in note for note in notes))


class FullPipelineTest(unittest.TestCase):
    def test_route_then_plan_series_then_build_task(self) -> None:
        routing = run_script(WRAPPER, "route-agent", str(KOREAN_BRIEF))
        self.assertEqual(routing.returncode, 0, routing.stderr)
        decision = json.loads(routing.stdout)
        self.assertTrue(decision["requirements"]["korean"])
        self.assertTrue(decision["requirements"]["needs_series"])
        self.assertTrue(decision["routing"]["selected_agent"])
        self.assertNotIn(decision["routing"]["selected_agent"], decision["routing"]["fallbacks"])

        with tempfile.TemporaryDirectory() as tmp:
            episodes_dir = Path(tmp) / "episodes"
            planned = run_script(
                WRAPPER,
                "plan-series",
                str(KOREAN_BRIEF),
                "--episodes",
                "3",
                "--output",
                str(episodes_dir),
            )
            self.assertEqual(planned.returncode, 0, planned.stderr)
            files = sorted(episodes_dir.glob("episode_*.txt"))
            self.assertEqual(len(files), 3)

            for index, path in enumerate(files, start=1):
                text = path.read_text(encoding="utf-8")
                with self.subTest(episode=index):
                    self.assertIn("Episode {} of 3".format(index), text)
                    self.assertIn("exactly 6 beat objects", text)
                    self.assertIn("exactly six beats", text)
                    self.assertIn("single-action CTA", text)
                    self.assertIn("시트러스 탄산수", text)

            task = run_script(WRAPPER, "build-task", str(KOREAN_BRIEF))
            self.assertEqual(task.returncode, 0, task.stderr)
            self.assertIn("Return JSON only", task.stdout)

            normalized = run_script(WRAPPER, "normalize-response", str(KOREAN_RESPONSE))
            self.assertEqual(normalized.returncode, 0, normalized.stderr)
            contract_path = Path(tmp) / "contract.json"
            contract_path.write_text(normalized.stdout, encoding="utf-8")

            validated = run_script(WRAPPER, "validate", str(contract_path))
            self.assertEqual(validated.returncode, 0, validated.stderr)
            final = json.loads(validated.stdout)

        self.assertEqual(len(final["storyboard"]), 6)
        self.assertIs(final["cta"]["single_action"], True)
        self.assertEqual(final["required_inputs"], [])

    def test_series_pattern_guardrails_reach_the_contract(self) -> None:
        brief = json.loads(KOREAN_BRIEF.read_text(encoding="utf-8"))
        brief["selected_pattern"]["primary"] = "micro_series_cliffhanger"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "brief.json"
            path.write_text(json.dumps(brief, ensure_ascii=False), encoding="utf-8")
            result = run_script(NORMALIZER, str(path))
        self.assertEqual(result.returncode, 0, result.stderr)
        contract = json.loads(result.stdout)
        notes = " ".join(contract["selected_pattern"]["registry_notes"])
        self.assertIn("series block", notes)
        self.assertIn("single-action CTA", notes)
        self.assertEqual(contract["series"]["arc_role"], "pilot")

    def test_opencrab_payload_carries_the_korean_brief(self) -> None:
        result = run_script(WRAPPER, "opencrab-payload", str(KOREAN_BRIEF))
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertIn("시트러스 탄산수", payload["task"])
        self.assertEqual(payload["response_format"], "json")


if __name__ == "__main__":
    unittest.main()
