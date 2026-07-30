"""Agent routing determinism and manifest-consistency tests."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from storyboard_kit.agent_router import (
    DEFAULT_ROUTING_PATH,
    load_routing,
    requirements_from_brief,
    route,
    score_agent,
)
from storyboard_kit.contract import normalize_contract
from storyboard_kit.runtime import BEAT_NAMES
from tests import FIXTURES_DIR, REPO_ROOT
from tests.test_regression_baseline import WRAPPER, run_script

REQUIRED_CAPABILITIES = (
    "strict_json",
    "long_context",
    "korean_fluent",
    "image_prompt_richness",
    "max_runtime_sec",
    "supports_series",
)


class RoutingTableTest(unittest.TestCase):
    def test_table_parses(self) -> None:
        table = load_routing()
        self.assertEqual(table["version"], 1)
        self.assertEqual(table["default"], "openai")
        self.assertEqual(len(table["agents"]), 3)

    def test_table_is_valid_json_on_disk(self) -> None:
        json.loads(DEFAULT_ROUTING_PATH.read_text(encoding="utf-8"))

    def test_agent_ids_are_unique(self) -> None:
        ids = [agent["id"] for agent in load_routing()["agents"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_default_agent_exists(self) -> None:
        table = load_routing()
        ids = {agent["id"] for agent in table["agents"]}
        self.assertIn(table["default"], ids)

    def test_every_agent_declares_all_capabilities(self) -> None:
        for agent in load_routing()["agents"]:
            with self.subTest(agent=agent["id"]):
                for key in REQUIRED_CAPABILITIES:
                    self.assertIn(key, agent["capabilities"])
                self.assertIsInstance(agent["priority"], int)
                self.assertIsInstance(agent["fallbacks"], list)

    def test_fallbacks_reference_real_agents_and_exclude_self(self) -> None:
        agents = load_routing()["agents"]
        ids = {agent["id"] for agent in agents}
        for agent in agents:
            with self.subTest(agent=agent["id"]):
                self.assertNotIn(agent["id"], agent["fallbacks"])
                for fallback in agent["fallbacks"]:
                    self.assertIn(fallback, ids)


class ManifestDriftTest(unittest.TestCase):
    """Line-based manifest checks: no YAML parser is available at runtime."""

    def test_every_manifest_file_exists_with_the_required_blocks(self) -> None:
        for agent in load_routing()["agents"]:
            with self.subTest(agent=agent["id"]):
                path = REPO_ROOT / agent["manifest"]
                self.assertTrue(path.is_file(), "missing manifest {}".format(agent["manifest"]))
                lines = path.read_text(encoding="utf-8").splitlines()
                self.assertIn("interface:", lines)
                self.assertIn("capabilities:", lines)

    def test_manifests_keep_the_original_interface_keys(self) -> None:
        for agent in load_routing()["agents"]:
            with self.subTest(agent=agent["id"]):
                text = (REPO_ROOT / agent["manifest"]).read_text(encoding="utf-8")
                for key in ("display_name:", "short_description:", "default_prompt:"):
                    self.assertIn(key, text)

    def test_manifest_max_runtime_matches_the_routing_table(self) -> None:
        for agent in load_routing()["agents"]:
            with self.subTest(agent=agent["id"]):
                text = (REPO_ROOT / agent["manifest"]).read_text(encoding="utf-8")
                expected = "max_runtime_sec: {}".format(agent["capabilities"]["max_runtime_sec"])
                self.assertIn(expected, text)


class DeterminismTest(unittest.TestCase):
    def test_routing_is_stable_across_repeated_calls(self) -> None:
        requirements = {
            "needs_strict_json": True,
            "runtime_sec": 60,
            "platform": "youtube_shorts",
            "needs_series": True,
            "korean": True,
        }
        first = route(requirements)
        for _ in range(20):
            self.assertEqual(route(requirements), first)

    def test_empty_requirements_return_the_declared_default(self) -> None:
        decision = route({})
        self.assertEqual(decision["selected_agent"], load_routing()["default"])
        self.assertTrue(decision["reason"])

    def test_fallbacks_never_contain_the_selected_agent(self) -> None:
        for requirements in (
            {},
            {"needs_strict_json": True, "runtime_sec": 15, "korean": False, "needs_series": False},
            {"needs_strict_json": True, "runtime_sec": 60, "korean": True, "needs_series": True},
        ):
            with self.subTest(requirements=requirements):
                decision = route(requirements)
                self.assertNotIn(decision["selected_agent"], decision["fallbacks"])

    def test_korean_series_and_english_short_spot_select_different_agents(self) -> None:
        korean_series = {
            "needs_strict_json": True,
            "runtime_sec": 60,
            "platform": "youtube_shorts",
            "needs_series": True,
            "korean": True,
        }
        english_single = {
            "needs_strict_json": True,
            "runtime_sec": 15,
            "platform": "tiktok",
            "needs_series": False,
            "korean": False,
        }
        first = route(korean_series)
        second = route(english_single)
        self.assertNotEqual(first["selected_agent"], second["selected_agent"])
        self.assertTrue(first["reason"])
        self.assertTrue(second["reason"])

    def test_score_agent_rewards_matching_capabilities(self) -> None:
        agents = {agent["id"]: agent for agent in load_routing()["agents"]}
        requirements = {"needs_strict_json": True, "korean": True, "needs_series": True, "runtime_sec": 60}
        self.assertGreater(
            score_agent(agents["claude"], requirements),
            score_agent(agents["gemini"], requirements),
        )

    def test_considered_lists_every_agent(self) -> None:
        decision = route({"needs_strict_json": True, "runtime_sec": 30})
        self.assertEqual(len(decision["considered"]), len(load_routing()["agents"]))


class RequirementsTest(unittest.TestCase):
    def test_korean_text_is_detected_from_intake(self) -> None:
        requirements = requirements_from_brief(
            {"intake": {"product": "탄산수 350ml 캔", "runtime_sec": 15, "platform": "릴스"}}
        )
        self.assertTrue(requirements["korean"])
        self.assertEqual(requirements["platform"], "instagram_reels")
        self.assertEqual(requirements["runtime_sec"], 15)

    def test_english_brief_is_not_flagged_korean(self) -> None:
        brief = json.loads((FIXTURES_DIR / "brief_60s.json").read_text(encoding="utf-8"))
        requirements = requirements_from_brief(brief)
        self.assertFalse(requirements["korean"])
        self.assertFalse(requirements["needs_series"])
        self.assertEqual(requirements["runtime_sec"], 60)

    def test_series_presence_is_detected(self) -> None:
        brief = json.loads((FIXTURES_DIR / "brief_series.json").read_text(encoding="utf-8"))
        self.assertTrue(requirements_from_brief(brief)["needs_series"])

    def test_explicit_language_tag_is_honoured(self) -> None:
        self.assertTrue(requirements_from_brief({"language": "ko", "intake": {}})["korean"])


class ContractIntegrationTest(unittest.TestCase):
    def base(self) -> dict:
        return {"intake": {"runtime_sec": 30}, "storyboard": [{"beat": name} for name in BEAT_NAMES]}

    def test_routing_is_recorded_only_when_passed_in(self) -> None:
        without = normalize_contract(self.base())
        self.assertNotIn("agent_routing", without)

        decision = route({"needs_strict_json": True, "runtime_sec": 30})
        with_routing = normalize_contract(self.base(), agent_routing=decision)
        self.assertEqual(with_routing["agent_routing"], decision)


class CliTest(unittest.TestCase):
    def test_route_agent_emits_requirements_and_routing(self) -> None:
        result = run_script(WRAPPER, "route-agent", str(FIXTURES_DIR / "brief_series.json"))
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertIn("requirements", payload)
        self.assertIn("routing", payload)
        self.assertTrue(payload["routing"]["selected_agent"])
        self.assertTrue(payload["routing"]["reason"])

    def test_route_agent_on_a_missing_file_is_an_io_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "nope.json"
            result = run_script(WRAPPER, "route-agent", str(missing))
        self.assertEqual(result.returncode, 3, result.stderr)


if __name__ == "__main__":
    unittest.main()
