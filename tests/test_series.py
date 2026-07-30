"""Series-campaign planning tests."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from storyboard_kit.contract import normalize_contract
from storyboard_kit.errors import ContractError
from storyboard_kit.runtime import BEAT_NAMES
from storyboard_kit.series import ARC_ROLES, default_arc_roles, episode_briefs, normalize_series
from tests import FIXTURES_DIR
from tests.test_regression_baseline import WRAPPER, run_script


class ArcRoleTest(unittest.TestCase):
    def test_documented_sequences(self) -> None:
        self.assertEqual(default_arc_roles(1), ["pilot"])
        self.assertEqual(default_arc_roles(2), ["pilot", "payoff"])
        self.assertEqual(default_arc_roles(3), ["pilot", "escalation", "payoff"])
        self.assertEqual(default_arc_roles(4), ["pilot", "escalation", "payoff", "finale"])
        self.assertEqual(
            default_arc_roles(5),
            ["pilot", "escalation", "escalation", "payoff", "finale"],
        )

    def test_role_count_always_matches_episode_count(self) -> None:
        for count in range(1, 13):
            with self.subTest(count=count):
                roles = default_arc_roles(count)
                self.assertEqual(len(roles), count)
                for role in roles:
                    self.assertIn(role, ARC_ROLES)

    def test_zero_episodes_is_rejected(self) -> None:
        with self.assertRaises(ContractError):
            default_arc_roles(0)


class NormalizeSeriesTest(unittest.TestCase):
    def test_defaults_are_filled(self) -> None:
        warnings: list = []
        series = normalize_series({}, warnings)
        self.assertEqual(series["episode_index"], 1)
        self.assertEqual(series["episode_count"], 1)
        self.assertEqual(series["arc_role"], "pilot")
        self.assertEqual(series["continuity_anchors"], [])
        self.assertEqual(series["campaign_id"], "")

    def test_index_beyond_count_is_rejected(self) -> None:
        with self.assertRaises(ContractError):
            normalize_series({"episode_index": 5, "episode_count": 3}, [])

    def test_zero_index_is_rejected(self) -> None:
        with self.assertRaises(ContractError):
            normalize_series({"episode_index": 0, "episode_count": 3}, [])

    def test_zero_count_is_rejected(self) -> None:
        with self.assertRaises(ContractError):
            normalize_series({"episode_count": 0}, [])

    def test_non_object_series_is_rejected(self) -> None:
        with self.assertRaises(ContractError):
            normalize_series(["pilot"], [])

    def test_unknown_arc_role_is_coerced_with_a_warning(self) -> None:
        warnings: list = []
        series = normalize_series({"episode_index": 2, "episode_count": 3, "arc_role": "climax"}, warnings)
        self.assertEqual(series["arc_role"], "escalation")
        self.assertTrue(warnings)

    def test_valid_arc_role_is_kept(self) -> None:
        series = normalize_series({"episode_index": 2, "episode_count": 3, "arc_role": "variation"}, [])
        self.assertEqual(series["arc_role"], "variation")

    def test_scalar_anchors_are_wrapped(self) -> None:
        series = normalize_series({"continuity_anchors": "one anchor"}, [])
        self.assertEqual(series["continuity_anchors"], ["one anchor"])


class ContractSeriesTest(unittest.TestCase):
    def test_series_block_is_normalized_when_present(self) -> None:
        brief = json.loads((FIXTURES_DIR / "brief_series.json").read_text(encoding="utf-8"))
        contract = normalize_contract(brief)
        self.assertEqual(contract["series"]["episode_count"], 3)
        self.assertEqual(contract["series"]["arc_role"], "pilot")
        self.assertEqual(len(contract["storyboard"]), 6)

    def test_contract_without_series_gains_no_series_key(self) -> None:
        contract = normalize_contract(
            {"intake": {"runtime_sec": 30}, "storyboard": [{"beat": name} for name in BEAT_NAMES]}
        )
        self.assertNotIn("series", contract)

    def test_golden_output_is_unchanged_without_a_series_key(self) -> None:
        result = run_script(
            "scripts/normalize_storyboard_contract.py",
            str(FIXTURES_DIR / "minimal_contract.json"),
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        expected = (FIXTURES_DIR / "expected_minimal_normalized.json").read_text(encoding="utf-8")
        self.assertEqual(result.stdout, expected)

    def test_bad_episode_index_exits_one(self) -> None:
        brief = json.loads((FIXTURES_DIR / "brief_series.json").read_text(encoding="utf-8"))
        brief["series"]["episode_index"] = 5
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "brief.json"
            path.write_text(json.dumps(brief), encoding="utf-8")
            result = run_script("scripts/normalize_storyboard_contract.py", str(path))
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("exceeds episode_count", result.stderr)


class EpisodeBriefTest(unittest.TestCase):
    def test_each_episode_keeps_six_beats_and_its_own_index(self) -> None:
        brief = json.loads((FIXTURES_DIR / "brief_series.json").read_text(encoding="utf-8"))
        episodes = episode_briefs(brief, 4)
        self.assertEqual(len(episodes), 4)
        for index, episode in enumerate(episodes, start=1):
            with self.subTest(episode=index):
                self.assertEqual(episode["series"]["episode_index"], index)
                self.assertEqual(episode["series"]["episode_count"], 4)
                self.assertEqual(len(episode["storyboard"]), 6)
                self.assertEqual(
                    episode["series"]["continuity_anchors"],
                    brief["series"]["continuity_anchors"],
                )

    def test_first_episode_has_no_carryover_and_last_has_no_setup(self) -> None:
        brief = json.loads((FIXTURES_DIR / "brief_series.json").read_text(encoding="utf-8"))
        episodes = episode_briefs(brief, 3)
        self.assertEqual(episodes[0]["series"]["carryover_from_previous"], "")
        self.assertEqual(episodes[-1]["series"]["setup_for_next"], "")
        self.assertTrue(episodes[1]["series"]["carryover_from_previous"])

    def test_episodes_do_not_share_mutable_state(self) -> None:
        brief = json.loads((FIXTURES_DIR / "brief_series.json").read_text(encoding="utf-8"))
        episodes = episode_briefs(brief, 3)
        episodes[0]["storyboard"][0]["beat"] = "mutated"
        self.assertEqual(episodes[1]["storyboard"][0]["beat"], "hook")


class PlanSeriesCliTest(unittest.TestCase):
    def test_four_episode_files_are_written(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "episodes"
            result = run_script(
                WRAPPER,
                "plan-series",
                str(FIXTURES_DIR / "brief_series.json"),
                "--episodes",
                "4",
                "--output",
                str(out),
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            files = sorted(out.glob("episode_*.txt"))
            self.assertEqual([path.name for path in files], [
                "episode_01.txt",
                "episode_02.txt",
                "episode_03.txt",
                "episode_04.txt",
            ])
            expected_roles = default_arc_roles(4)
            for index, path in enumerate(files, start=1):
                text = path.read_text(encoding="utf-8")
                with self.subTest(episode=index):
                    self.assertIn("Episode {} of 4".format(index), text)
                    self.assertIn(expected_roles[index - 1], text)
                    self.assertIn("exactly six beats", text)
                    self.assertIn("single-action CTA", text)

    def test_stdout_stream_when_output_is_omitted(self) -> None:
        result = run_script(
            WRAPPER,
            "plan-series",
            str(FIXTURES_DIR / "brief_series.json"),
            "--episodes",
            "2",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Episode 1 of 2", result.stdout)
        self.assertIn("Episode 2 of 2", result.stdout)

    def test_zero_episodes_is_a_usage_error(self) -> None:
        result = run_script(
            WRAPPER,
            "plan-series",
            str(FIXTURES_DIR / "brief_series.json"),
            "--episodes",
            "0",
        )
        self.assertEqual(result.returncode, 2, result.stderr)


if __name__ == "__main__":
    unittest.main()
