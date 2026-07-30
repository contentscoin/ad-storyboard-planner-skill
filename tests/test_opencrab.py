"""OpenCrab configuration, drift-guard, and offline submission tests.

No test in this module touches the network.
"""

from __future__ import annotations

import json
import unittest
import urllib.request

from storyboard_kit.errors import UsageError
from storyboard_kit.opencrab import (
    DEFAULT_CONFIG_PATH,
    build_payload,
    load_config,
    resolve_credentials,
    submit,
)
from tests import FIXTURES_DIR, REPO_ROOT
from tests.test_regression_baseline import WRAPPER, run_script

UUID_LENGTH = 36


class ConfigShapeTest(unittest.TestCase):
    def test_config_parses(self) -> None:
        config = load_config()
        self.assertEqual(config["project"], "ad-storyboard-skill-crabagent")
        self.assertEqual(config["status"], "active")

    def test_config_is_valid_json_on_disk(self) -> None:
        json.loads(DEFAULT_CONFIG_PATH.read_text(encoding="utf-8"))

    def test_exactly_four_korean_shard_packages(self) -> None:
        shards = load_config()["korean_shard_packages"]
        self.assertEqual(len(shards), 4)
        self.assertEqual(len(set(shards)), 4)

    def test_exactly_twelve_package_nodes(self) -> None:
        nodes = load_config()["package_nodes"]
        self.assertEqual(len(nodes), 12)

    def test_every_id_looks_like_a_uuid(self) -> None:
        config = load_config()
        ids = [config["project_id"], config["workflow_id"], config["kernel_package"]]
        ids.extend(config["korean_shard_packages"])
        ids.extend(config["package_nodes"].values())
        for value in ids:
            with self.subTest(value=value):
                self.assertEqual(len(value), UUID_LENGTH)


class DriftGuardTest(unittest.TestCase):
    """Every id in opencrab.json must also appear in both human-facing docs."""

    def collect_ids(self) -> list:
        config = load_config()
        ids = {config["project_id"], config["workflow_id"], config["kernel_package"]}
        ids.update(config["korean_shard_packages"])
        ids.update(config["package_nodes"].values())
        return sorted(ids)

    def test_ids_appear_in_skill_md(self) -> None:
        doc = (REPO_ROOT / "SKILL.md").read_text(encoding="utf-8")
        for value in self.collect_ids():
            with self.subTest(value=value):
                self.assertIn(value, doc)

    def test_ids_appear_in_the_workflow_reference(self) -> None:
        doc = (REPO_ROOT / "references" / "opencrab-workflow.md").read_text(encoding="utf-8")
        for value in self.collect_ids():
            with self.subTest(value=value):
                self.assertIn(value, doc)

    def test_node_names_appear_in_the_workflow_reference(self) -> None:
        doc = (REPO_ROOT / "references" / "opencrab-workflow.md").read_text(encoding="utf-8")
        for name in load_config()["package_nodes"]:
            with self.subTest(name=name):
                self.assertIn(name, doc)


class PayloadTest(unittest.TestCase):
    def test_payload_carries_the_configured_ids(self) -> None:
        config = load_config()
        payload = build_payload({"product": "test"}, "do the thing")
        self.assertEqual(payload["project_id"], config["project_id"])
        self.assertEqual(payload["workflow_id"], config["workflow_id"])
        self.assertEqual(payload["task"], "do the thing")
        self.assertEqual(payload["inputs"], {"product": "test"})
        self.assertEqual(payload["response_format"], "json")


class CredentialTest(unittest.TestCase):
    def test_missing_endpoint_raises_usage_error(self) -> None:
        with self.assertRaises(UsageError):
            resolve_credentials(endpoint="", token="")

    def test_missing_token_raises_usage_error(self) -> None:
        with self.assertRaises(UsageError):
            resolve_credentials(endpoint="https://example.invalid/run", token="")

    def test_submit_without_endpoint_raises_before_any_network_call(self) -> None:
        original = urllib.request.urlopen

        def explode(*_args: object, **_kwargs: object) -> None:
            raise AssertionError("submit must not open a connection without credentials")

        urllib.request.urlopen = explode  # type: ignore[assignment]
        try:
            with self.assertRaises(UsageError):
                submit({"task": "x"}, endpoint="", token="")
        finally:
            urllib.request.urlopen = original  # type: ignore[assignment]


class CliTest(unittest.TestCase):
    def test_opencrab_payload_is_offline_and_valid_json(self) -> None:
        result = run_script(WRAPPER, "opencrab-payload", str(FIXTURES_DIR / "brief_15s.json"))
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["project_id"], load_config()["project_id"])
        self.assertIn("Return JSON only", payload["task"])

    def test_dry_run_exits_zero_and_prints_the_payload(self) -> None:
        result = run_script(WRAPPER, "submit", str(FIXTURES_DIR / "brief_15s.json"), "--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["workflow_id"], load_config()["workflow_id"])

    def test_submit_without_credentials_is_a_usage_error(self) -> None:
        result = run_script(WRAPPER, "submit", str(FIXTURES_DIR / "brief_15s.json"), env_overrides={})
        self.assertEqual(result.returncode, 2, result.stderr)


if __name__ == "__main__":
    unittest.main()
