"""Runtime preset and scaling tests.

The six-beat count is an invariant at every runtime; only timecodes and
durations change.
"""

from __future__ import annotations

import json
import unittest

from storyboard_kit.contract import normalize_contract
from storyboard_kit.runtime import (
    BEAT_NAMES,
    BEATS,
    RUNTIME_PRESETS,
    preset_label,
    resolve_beat_plan,
    scale_plan,
)
from tests import FIXTURES_DIR


def parse_timecode(timecode: str) -> tuple:
    start, end = timecode.rstrip("s").split("-")
    return int(start), int(end)


class PresetIntegrityTest(unittest.TestCase):
    def test_every_preset_has_the_six_canonical_beats_in_order(self) -> None:
        for runtime_sec, plan in RUNTIME_PRESETS.items():
            with self.subTest(runtime=runtime_sec):
                self.assertEqual(len(plan), 6)
                self.assertEqual(tuple(name for name, _, _ in plan), BEAT_NAMES)

    def test_every_preset_sums_to_its_runtime(self) -> None:
        for runtime_sec, plan in RUNTIME_PRESETS.items():
            with self.subTest(runtime=runtime_sec):
                self.assertEqual(sum(duration for _, _, duration in plan), runtime_sec)

    def test_every_preset_has_contiguous_timecodes(self) -> None:
        for runtime_sec, plan in RUNTIME_PRESETS.items():
            with self.subTest(runtime=runtime_sec):
                cursor = 0
                for _, timecode, duration in plan:
                    start, end = parse_timecode(timecode)
                    self.assertEqual(start, cursor, "gap or overlap at {}".format(timecode))
                    self.assertEqual(end - start, duration)
                    cursor = end
                self.assertEqual(cursor, runtime_sec)

    def test_beats_alias_is_the_30s_preset(self) -> None:
        self.assertEqual(BEATS, RUNTIME_PRESETS[30])


class ScalingTest(unittest.TestCase):
    def test_scaled_runtimes_sum_exactly_and_stay_positive(self) -> None:
        for runtime_sec in (7, 20, 45, 12, 90, 6):
            with self.subTest(runtime=runtime_sec):
                plan = scale_plan(runtime_sec)
                self.assertEqual(len(plan), 6)
                self.assertEqual(tuple(name for name, _, _ in plan), BEAT_NAMES)
                durations = [duration for _, _, duration in plan]
                self.assertEqual(sum(durations), runtime_sec)
                for duration in durations:
                    self.assertGreaterEqual(duration, 1)

    def test_scaled_timecodes_are_contiguous(self) -> None:
        plan = scale_plan(45)
        cursor = 0
        for _, timecode, duration in plan:
            start, end = parse_timecode(timecode)
            self.assertEqual(start, cursor)
            self.assertEqual(end - start, duration)
            cursor = end
        self.assertEqual(cursor, 45)

    def test_preset_runtimes_resolve_without_warnings(self) -> None:
        for runtime_sec in (15, 30, 60):
            plan, resolved, warnings = resolve_beat_plan(runtime_sec)
            self.assertEqual(resolved, runtime_sec)
            self.assertEqual(warnings, [])
            self.assertEqual(plan, RUNTIME_PRESETS[runtime_sec])

    def test_unsupported_runtime_warns_but_does_not_fail(self) -> None:
        plan, resolved, warnings = resolve_beat_plan(20)
        self.assertEqual(resolved, 20)
        self.assertTrue(warnings)
        self.assertEqual(sum(duration for _, _, duration in plan), 20)
        self.assertEqual(preset_label(20), "scaled")

    def test_missing_and_invalid_runtimes_fall_back_to_30(self) -> None:
        for value in (None, "", "nonsense", 0, -5, [1, 2]):
            with self.subTest(value=value):
                plan, resolved, warnings = resolve_beat_plan(value)
                self.assertEqual(resolved, 30)
                self.assertEqual(plan, RUNTIME_PRESETS[30])
                self.assertTrue(warnings)

    def test_numeric_strings_are_accepted(self) -> None:
        _, resolved, _ = resolve_beat_plan("15")
        self.assertEqual(resolved, 15)


class ContractRuntimeTest(unittest.TestCase):
    def load(self, name: str) -> dict:
        return json.loads((FIXTURES_DIR / name).read_text(encoding="utf-8"))

    def test_15s_brief_produces_the_15s_plan(self) -> None:
        contract = normalize_contract(self.load("brief_15s.json"))
        self.assertEqual(contract["runtime_plan"]["runtime_sec"], 15)
        self.assertEqual(contract["runtime_plan"]["preset"], "15s")
        self.assertEqual(contract["runtime_plan"]["total_duration_sec"], 15)
        self.assertEqual(
            [beat["timecode"] for beat in contract["storyboard"]],
            [timecode for _, timecode, _ in RUNTIME_PRESETS[15]],
        )
        self.assertEqual(
            [beat["video_prompt_block"]["duration_sec"] for beat in contract["storyboard"]],
            [duration for _, _, duration in RUNTIME_PRESETS[15]],
        )

    def test_60s_brief_produces_the_60s_plan(self) -> None:
        contract = normalize_contract(self.load("brief_60s.json"))
        self.assertEqual(contract["runtime_plan"]["preset"], "60s")
        self.assertEqual(contract["runtime_plan"]["total_duration_sec"], 60)
        self.assertEqual(len(contract["storyboard"]), 6)
        self.assertEqual(contract["storyboard"][3]["timecode"], "23-40s")

    def test_contract_without_runtime_uses_the_30s_preset(self) -> None:
        contract = normalize_contract(self.load("minimal_contract.json"))
        self.assertEqual(contract["runtime_plan"]["runtime_sec"], 30)
        self.assertEqual(contract["runtime_plan"]["preset"], "30s")
        self.assertEqual(contract["storyboard"][0]["timecode"], "0-3s")

    def test_beat_count_is_six_at_every_runtime(self) -> None:
        for runtime_sec in (15, 20, 30, 45, 60):
            with self.subTest(runtime=runtime_sec):
                payload = {
                    "intake": {"runtime_sec": runtime_sec},
                    "storyboard": [{"beat": name} for name in BEAT_NAMES],
                }
                contract = normalize_contract(payload)
                self.assertEqual(len(contract["storyboard"]), 6)
                total = sum(beat["video_prompt_block"]["duration_sec"] for beat in contract["storyboard"])
                self.assertEqual(total, contract["runtime_plan"]["runtime_sec"])


if __name__ == "__main__":
    unittest.main()
