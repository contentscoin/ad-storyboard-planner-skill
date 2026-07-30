"""Tests for the FastAPI server endpoints.

These tests are skipped gracefully when fastapi or httpx is not installed,
so they do not break the stdlib-only run_checks.py suite.
"""

from __future__ import annotations

import copy
import json
import unittest
from typing import Any, Dict

try:
    from fastapi.testclient import TestClient

    from storyboard_kit.server import create_app

    HAS_FASTAPI = True
except ImportError:
    HAS_FASTAPI = False

from tests import FIXTURES_DIR


def _load_fixture(name: str) -> Dict[str, Any]:
    path = FIXTURES_DIR / name
    return json.loads(path.read_text(encoding="utf-8"))


@unittest.skipUnless(HAS_FASTAPI, "fastapi not installed")
class HealthAndVersionTest(unittest.TestCase):
    """Test system endpoints."""

    def setUp(self) -> None:
        self.app = create_app()
        self.client = TestClient(self.app)

    def test_health(self) -> None:
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "ok")

    def test_version(self) -> None:
        response = self.client.get("/version")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["version"], "0.2.0")


@unittest.skipUnless(HAS_FASTAPI, "fastapi not installed")
class NormalizeEndpointTest(unittest.TestCase):
    """Test the /api/v1/normalize endpoint."""

    def setUp(self) -> None:
        self.app = create_app()
        self.client = TestClient(self.app)

    def test_normalize_valid_contract(self) -> None:
        contract = _load_fixture("brief_korean_reels.json")
        response = self.client.post("/api/v1/normalize", json={"contract": contract})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("contract", data)
        self.assertEqual(len(data["contract"]["storyboard"]), 6)

    def test_normalize_invalid_contract(self) -> None:
        response = self.client.post("/api/v1/normalize", json={"contract": {"storyboard": []}})
        self.assertEqual(response.status_code, 422)

    def test_normalize_missing_storyboard(self) -> None:
        response = self.client.post("/api/v1/normalize", json={"contract": {}})
        self.assertEqual(response.status_code, 422)


@unittest.skipUnless(HAS_FASTAPI, "fastapi not installed")
class BuildTaskEndpointTest(unittest.TestCase):
    """Test the /api/v1/build-task endpoint."""

    def setUp(self) -> None:
        self.app = create_app()
        self.client = TestClient(self.app)

    def test_build_task(self) -> None:
        brief = _load_fixture("brief_korean_reels.json")
        response = self.client.post("/api/v1/build-task", json={"brief": brief})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("task_prompt", data)
        self.assertIn("storyboard", data["task_prompt"])


@unittest.skipUnless(HAS_FASTAPI, "fastapi not installed")
class ValidateEndpointTest(unittest.TestCase):
    """Test the /api/v1/validate endpoint."""

    def setUp(self) -> None:
        self.app = create_app()
        self.client = TestClient(self.app)

    def test_validate_normalized_contract(self) -> None:
        from storyboard_kit import normalize_contract

        contract = _load_fixture("brief_korean_reels.json")
        normalized = normalize_contract(copy.deepcopy(contract))
        response = self.client.post("/api/v1/validate", json={"contract": normalized})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("ready", data)
        self.assertIn("issues", data)
        self.assertIn("beats", data)


@unittest.skipUnless(HAS_FASTAPI, "fastapi not installed")
class RunHarnessEndpointTest(unittest.TestCase):
    """Test the /api/v1/run-harness endpoint."""

    def setUp(self) -> None:
        self.app = create_app()
        self.client = TestClient(self.app)

    def test_run_harness_valid(self) -> None:
        from storyboard_kit import normalize_contract

        contract = _load_fixture("brief_korean_reels.json")
        normalized = normalize_contract(copy.deepcopy(contract))
        response = self.client.post("/api/v1/run-harness", json={"brief": normalized})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("stages", data)
        self.assertIn("all_passed", data)
        self.assertIn("summary", data)
        self.assertTrue(data["all_passed"])

    def test_run_harness_minimal(self) -> None:
        response = self.client.post("/api/v1/run-harness", json={"brief": {}})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("stages", data)
        self.assertIn("all_passed", data)


@unittest.skipUnless(HAS_FASTAPI, "fastapi not installed")
class RouteAgentEndpointTest(unittest.TestCase):
    """Test the /api/v1/route-agent endpoint."""

    def setUp(self) -> None:
        self.app = create_app()
        self.client = TestClient(self.app)

    def test_route_agent(self) -> None:
        brief = _load_fixture("brief_korean_reels.json")
        response = self.client.post("/api/v1/route-agent", json={"brief": brief})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("requirements", data)
        self.assertIn("decision", data)
        self.assertIn("selected_agent", data["decision"])


@unittest.skipUnless(HAS_FASTAPI, "fastapi not installed")
class PlanSeriesEndpointTest(unittest.TestCase):
    """Test the /api/v1/plan-series endpoint."""

    def setUp(self) -> None:
        self.app = create_app()
        self.client = TestClient(self.app)

    def test_plan_series(self) -> None:
        brief = _load_fixture("brief_korean_reels.json")
        response = self.client.post(
            "/api/v1/plan-series", json={"brief": brief, "episode_count": 3}
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("episodes", data)
        self.assertEqual(len(data["episodes"]), 3)


@unittest.skipUnless(HAS_FASTAPI, "fastapi not installed")
class ProductionPlanEndpointTest(unittest.TestCase):
    """Test the /api/v1/production-plan endpoint."""

    def setUp(self) -> None:
        self.app = create_app()
        self.client = TestClient(self.app)

    def test_production_plan(self) -> None:
        from storyboard_kit import normalize_contract

        contract = _load_fixture("brief_korean_reels.json")
        normalized = normalize_contract(copy.deepcopy(contract))
        response = self.client.post("/api/v1/production-plan", json={"contract": normalized})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("stages", data)
        self.assertEqual(len(data["stages"]), 8)


if __name__ == "__main__":
    unittest.main()
