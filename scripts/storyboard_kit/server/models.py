"""Pydantic v2 request/response models for the storyboard API."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Normalize
# ---------------------------------------------------------------------------


class NormalizeRequest(BaseModel):
    contract: Dict[str, Any] = Field(..., description="Storyboard contract JSON object")
    agent_routing: Optional[Dict[str, Any]] = Field(
        default=None, description="Optional agent routing decision to attach"
    )


class NormalizeResponse(BaseModel):
    contract: Dict[str, Any] = Field(..., description="Normalized contract")


# ---------------------------------------------------------------------------
# Build Task
# ---------------------------------------------------------------------------


class BuildTaskRequest(BaseModel):
    brief: Dict[str, Any] = Field(..., description="Brief JSON to render as a task prompt")


class BuildTaskResponse(BaseModel):
    task_prompt: str = Field(..., description="Rendered task prompt for the LLM")


# ---------------------------------------------------------------------------
# Validate
# ---------------------------------------------------------------------------


class ValidateRequest(BaseModel):
    contract: Dict[str, Any] = Field(..., description="Contract to validate for production readiness")


class ValidateResponse(BaseModel):
    ready: bool = Field(..., description="Whether the contract is production-ready")
    issues: List[str] = Field(default_factory=list, description="List of issues found")
    beats: List[Dict[str, Any]] = Field(default_factory=list, description="Per-beat readiness")


# ---------------------------------------------------------------------------
# Run Harness
# ---------------------------------------------------------------------------


class RunHarnessRequest(BaseModel):
    brief: Dict[str, Any] = Field(..., description="Brief or contract to run through the harness")
    options: Optional[Dict[str, Any]] = Field(default=None, description="Optional harness options")


class RunHarnessResponse(BaseModel):
    stages: List[Dict[str, Any]] = Field(..., description="Per-stage results")
    all_passed: bool = Field(..., description="Whether all stages passed")
    summary: str = Field(..., description="Human-readable summary")


# ---------------------------------------------------------------------------
# Production Plan
# ---------------------------------------------------------------------------


class ProductionPlanRequest(BaseModel):
    contract: Dict[str, Any] = Field(..., description="Normalized contract for production planning")


class ProductionPlanResponse(BaseModel):
    stages: List[Dict[str, Any]] = Field(..., description="Production stage plan")


# ---------------------------------------------------------------------------
# Route Agent
# ---------------------------------------------------------------------------


class RouteAgentRequest(BaseModel):
    brief: Dict[str, Any] = Field(..., description="Brief to derive routing requirements from")


class RouteAgentResponse(BaseModel):
    requirements: Dict[str, Any] = Field(..., description="Derived routing requirements")
    decision: Dict[str, Any] = Field(..., description="Agent routing decision")


# ---------------------------------------------------------------------------
# Plan Series
# ---------------------------------------------------------------------------


class PlanSeriesRequest(BaseModel):
    brief: Dict[str, Any] = Field(..., description="Base brief for the series")
    episode_count: int = Field(..., ge=1, description="Number of episodes to plan")


class PlanSeriesResponse(BaseModel):
    episodes: List[Dict[str, Any]] = Field(..., description="Per-episode brief variants")


# ---------------------------------------------------------------------------
# Submit Local
# ---------------------------------------------------------------------------


class SubmitLocalRequest(BaseModel):
    payload: Dict[str, Any] = Field(..., description="OpenCrab-style payload with inputs and task")
    llm_cmd: Optional[str] = Field(default=None, description="LLM command override")
    timeout: int = Field(default=120, ge=1, description="Timeout in seconds")


class SubmitLocalResponse(BaseModel):
    result: Dict[str, Any] = Field(..., description="Parsed JSON response from the LLM")


# ---------------------------------------------------------------------------
# Health / Version
# ---------------------------------------------------------------------------


class HealthResponse(BaseModel):
    status: str = Field(default="ok")


class VersionResponse(BaseModel):
    version: str
