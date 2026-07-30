"""CLI logging and exit-code contract tests."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from tests import FIXTURES_DIR
from tests.test_regression_baseline import NORMALIZER, WRAPPER, run_script, write_temp_json


class LoggingSeparationTest(unittest.TestCase):
    def test_stdout_is_still_json_when_verbose(self) -> None:
        result = run_script(NORMALIZER, str(FIXTURES_DIR / "minimal_contract.json"), "-v")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(len(payload["storyboard"]), 6)
        self.assertIn("normalized 6 beats", result.stderr)

    def test_json_log_format_emits_one_object_per_line(self) -> None:
        result = run_script(
            NORMALIZER,
            str(FIXTURES_DIR / "minimal_contract.json"),
            "-v",
            "--log-format",
            "json",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        json.loads(result.stdout)
        lines = [line for line in result.stderr.splitlines() if line.strip()]
        self.assertTrue(lines, "expected at least one log record on stderr")
        for line in lines:
            record = json.loads(line)
            self.assertIn("level", record)
            self.assertIn("logger", record)
            self.assertIn("msg", record)

    def test_quiet_suppresses_info_logs(self) -> None:
        result = run_script(NORMALIZER, str(FIXTURES_DIR / "minimal_contract.json"), "-v", "--quiet")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr.strip(), "")


class ExitCodeTest(unittest.TestCase):
    def test_missing_input_path_is_io_error(self) -> None:
        result = run_script(NORMALIZER, "tests/fixtures/definitely_missing.json")
        self.assertEqual(result.returncode, 3, result.stderr)

    def test_five_beat_contract_is_contract_error(self) -> None:
        payload = {"storyboard": [{"beat": "hook"} for _ in range(5)]}
        with tempfile.TemporaryDirectory() as tmp:
            path = write_temp_json(tmp, "contract.json", payload)
            result = run_script(NORMALIZER, str(path))
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("exactly 6 beats", result.stderr)

    def test_malformed_json_is_contract_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "broken.json"
            path.write_text("{nope", encoding="utf-8")
            result = run_script(NORMALIZER, str(path))
        self.assertEqual(result.returncode, 1, result.stderr)

    def test_unknown_subcommand_is_usage_error(self) -> None:
        result = run_script(WRAPPER, "not-a-command", "brief.json")
        self.assertEqual(result.returncode, 2, result.stderr)

    def test_no_subcommand_is_usage_error(self) -> None:
        result = run_script(WRAPPER)
        self.assertEqual(result.returncode, 2, result.stderr)


if __name__ == "__main__":
    unittest.main()
