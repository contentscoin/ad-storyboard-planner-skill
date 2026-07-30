"""Tests for the local LLM backend module.

No test in this module touches the network or invokes a real LLM.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest
from unittest.mock import patch

from storyboard_kit.errors import ContractError, UsageError
from storyboard_kit.llm_backend import (
    ENV_LLM_CMD,
    build_llm_prompt,
    invoke_local_llm,
    parse_llm_response,
    resolve_llm_cmd,
    submit_local,
)
from storyboard_kit.opencrab import resolve_backend
from tests import FIXTURES_DIR, REPO_ROOT
from tests.test_regression_baseline import WRAPPER, run_script


class BuildLlmPromptTest(unittest.TestCase):
    """build_llm_prompt produces a prompt containing the brief and schema."""

    def test_prompt_contains_brief_json(self) -> None:
        payload = {
            "project_id": "test-id",
            "workflow_id": "wf-id",
            "task": "Generate a storyboard",
            "inputs": {"product": "Shampoo", "platform": "instagram_reels"},
            "response_format": "json",
        }
        prompt = build_llm_prompt(payload)
        self.assertIn("Shampoo", prompt)
        self.assertIn("instagram_reels", prompt)

    def test_prompt_contains_schema_requirements(self) -> None:
        payload = {
            "task": "Generate a storyboard",
            "inputs": {"product": "Soap"},
        }
        prompt = build_llm_prompt(payload)
        self.assertIn("Return JSON only", prompt)
        self.assertIn("exactly 6 beat objects", prompt)

    def test_prompt_contains_task_text(self) -> None:
        payload = {
            "task": "Generate a complete original advertising storyboard contract",
            "inputs": {},
        }
        prompt = build_llm_prompt(payload)
        self.assertIn("Generate a complete original advertising storyboard contract", prompt)

    def test_prompt_handles_empty_inputs(self) -> None:
        payload = {"task": "do the thing", "inputs": {}}
        prompt = build_llm_prompt(payload)
        self.assertIn("do the thing", prompt)
        self.assertIn("{}", prompt)


class ParseLlmResponseTest(unittest.TestCase):
    """parse_llm_response extracts valid JSON from typical LLM outputs."""

    def test_raw_json(self) -> None:
        data = {"storyboard": [{"beat": "hook"}]}
        raw = json.dumps(data)
        result = parse_llm_response(raw)
        self.assertEqual(result, data)

    def test_fenced_json(self) -> None:
        data = {"storyboard": [{"beat": "tension"}]}
        raw = "Here is the contract:\n```json\n{}\n```\nDone.".format(json.dumps(data))
        result = parse_llm_response(raw)
        self.assertEqual(result, data)

    def test_json_with_preamble(self) -> None:
        data = {"intake": {"product": "Soap"}, "storyboard": []}
        raw = "Sure! Here is the storyboard:\n\n" + json.dumps(data, indent=2) + "\n\nHope this helps!"
        result = parse_llm_response(raw)
        self.assertEqual(result, data)

    def test_invalid_json_raises_contract_error(self) -> None:
        with self.assertRaises(ContractError):
            parse_llm_response("This is not JSON at all")


class InvokeLocalLlmTest(unittest.TestCase):
    """invoke_local_llm error handling without actual LLM calls."""

    def test_raises_usage_error_when_no_command_configured(self) -> None:
        with patch.dict(os.environ, {}, clear=False):
            env = os.environ.copy()
            env.pop(ENV_LLM_CMD, None)
            with patch.dict(os.environ, env, clear=True):
                with self.assertRaises(UsageError):
                    invoke_local_llm("hello", llm_cmd=None)

    def test_raises_contract_error_on_nonzero_exit(self) -> None:
        # Use a command that always fails (false returns exit code 1)
        with self.assertRaises(ContractError) as ctx:
            invoke_local_llm("test", llm_cmd="/bin/false")
        self.assertIn("exited with code 1", str(ctx.exception))

    def test_successful_invocation_returns_stdout(self) -> None:
        result = invoke_local_llm("hello world", llm_cmd="cat")
        self.assertEqual(result, "hello world")

    def test_explicit_llm_cmd_overrides_env(self) -> None:
        with patch.dict(os.environ, {ENV_LLM_CMD: "exit 1"}):
            # cat should succeed despite env being set to a failing command
            result = invoke_local_llm("data", llm_cmd="cat")
            self.assertEqual(result, "data")


class ResolveLlmCmdTest(unittest.TestCase):
    """resolve_llm_cmd resolves from argument or environment."""

    def test_argument_takes_precedence(self) -> None:
        with patch.dict(os.environ, {ENV_LLM_CMD: "env_cmd"}):
            self.assertEqual(resolve_llm_cmd("arg_cmd"), "arg_cmd")

    def test_falls_back_to_env(self) -> None:
        with patch.dict(os.environ, {ENV_LLM_CMD: "env_cmd"}):
            self.assertEqual(resolve_llm_cmd(None), "env_cmd")

    def test_raises_when_nothing_set(self) -> None:
        with patch.dict(os.environ, {}, clear=False):
            env = os.environ.copy()
            env.pop(ENV_LLM_CMD, None)
            with patch.dict(os.environ, env, clear=True):
                with self.assertRaises(UsageError):
                    resolve_llm_cmd(None)


class ResolveBackendTest(unittest.TestCase):
    """resolve_backend returns the correct backend based on environment."""

    def test_local_when_llm_cmd_set(self) -> None:
        with patch.dict(os.environ, {ENV_LLM_CMD: "ollama run mistral"}, clear=False):
            self.assertEqual(resolve_backend(), "local")

    def test_remote_when_only_api_url_set(self) -> None:
        env = os.environ.copy()
        env.pop(ENV_LLM_CMD, None)
        env["OPENCRAB_API_URL"] = "https://example.invalid/api"
        with patch.dict(os.environ, env, clear=True):
            self.assertEqual(resolve_backend(), "remote")

    def test_local_takes_precedence_over_remote(self) -> None:
        with patch.dict(os.environ, {
            ENV_LLM_CMD: "ollama run mistral",
            "OPENCRAB_API_URL": "https://example.invalid/api",
        }):
            self.assertEqual(resolve_backend(), "local")

    def test_raises_when_neither_set(self) -> None:
        env = os.environ.copy()
        env.pop(ENV_LLM_CMD, None)
        env.pop("OPENCRAB_API_URL", None)
        with patch.dict(os.environ, env, clear=True):
            with self.assertRaises(UsageError):
                resolve_backend()


class CliSubmitLocalTest(unittest.TestCase):
    """CLI-level tests for the submit-local subcommand."""

    def test_dry_run_exits_zero_and_prints_prompt(self) -> None:
        brief_path = str(FIXTURES_DIR / "brief_korean_reels.json")
        result = run_script(
            WRAPPER, "submit-local", brief_path, "--dry-run",
            env_overrides={ENV_LLM_CMD: "echo"},
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        # The prompt should contain schema requirements
        self.assertIn("Return JSON only", result.stdout)
        self.assertIn("exactly 6 beat objects", result.stdout)

    def test_dry_run_without_llm_cmd_still_works(self) -> None:
        brief_path = str(FIXTURES_DIR / "brief_korean_reels.json")
        result = run_script(
            WRAPPER, "submit-local", brief_path, "--dry-run",
            env_overrides={},
        )
        # dry-run does not need OPENCRAB_LLM_CMD
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_submit_local_without_cmd_is_usage_error(self) -> None:
        brief_path = str(FIXTURES_DIR / "brief_korean_reels.json")
        result = run_script(
            WRAPPER, "submit-local", brief_path,
            env_overrides={},
        )
        self.assertEqual(result.returncode, 2, result.stderr)


class SubmitLocalIntegrationTest(unittest.TestCase):
    """In-process submit_local tests using a mock command."""

    def test_submit_local_with_echo(self) -> None:
        """echo produces no valid JSON, so this should raise ContractError."""
        payload = {
            "task": "Generate storyboard",
            "inputs": {"product": "test"},
        }
        with self.assertRaises(ContractError):
            submit_local(payload, llm_cmd="echo nope")

    def test_submit_local_with_cat_and_json_payload(self) -> None:
        """Use a small script to emit valid JSON on stdout.

        This verifies the pipeline runs without crashing on a parseable input.
        """
        import tempfile
        contract = {"storyboard": [{"beat": "hook"}], "intake": {}}
        # Write valid JSON to a temp file and use cat to emit it
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(contract, f)
            tmp_path = f.name
        try:
            payload = {
                "task": "Generate storyboard",
                "inputs": {"product": "test"},
            }
            result = submit_local(payload, llm_cmd="cat {}".format(tmp_path))
            self.assertEqual(result["storyboard"][0]["beat"], "hook")
        finally:
            os.unlink(tmp_path)


if __name__ == "__main__":
    unittest.main()
