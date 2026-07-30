"""API route handlers for the storyboard server."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from .. import (
    ContractError,
    UsageError,
    __version__,
    build_task,
    episode_briefs,
    harness_summary,
    normalize_contract,
    production_plan_from_contract,
    requirements_from_brief,
    route,
    run_harness,
    submit_local,
    validate_production_readiness,
)
from .models import (
    BuildTaskRequest,
    BuildTaskResponse,
    HealthResponse,
    NormalizeRequest,
    NormalizeResponse,
    PlanSeriesRequest,
    PlanSeriesResponse,
    ProductionPlanRequest,
    ProductionPlanResponse,
    RouteAgentRequest,
    RouteAgentResponse,
    RunHarnessRequest,
    RunHarnessResponse,
    SubmitLocalRequest,
    SubmitLocalResponse,
    ValidateRequest,
    ValidateResponse,
    VersionResponse,
)

router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["system"])
async def health() -> HealthResponse:
    """Health check endpoint."""
    return HealthResponse(status="ok")


@router.get("/version", response_model=VersionResponse, tags=["system"])
async def version() -> VersionResponse:
    """Return the current storyboard_kit version."""
    return VersionResponse(version=__version__)


@router.post("/api/v1/normalize", response_model=NormalizeResponse, tags=["pipeline"])
async def normalize(request: NormalizeRequest) -> NormalizeResponse:
    """Normalize a storyboard contract."""
    try:
        result = normalize_contract(request.contract, agent_routing=request.agent_routing)
    except ContractError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except UsageError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return NormalizeResponse(contract=result)


@router.post("/api/v1/build-task", response_model=BuildTaskResponse, tags=["pipeline"])
async def build_task_endpoint(request: BuildTaskRequest) -> BuildTaskResponse:
    """Render a task prompt from a brief."""
    try:
        result = build_task(request.brief)
    except ContractError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except UsageError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return BuildTaskResponse(task_prompt=result)


@router.post("/api/v1/validate", response_model=ValidateResponse, tags=["pipeline"])
async def validate(request: ValidateRequest) -> ValidateResponse:
    """Validate a contract for production readiness."""
    try:
        result = validate_production_readiness(request.contract)
    except ContractError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except UsageError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return ValidateResponse(
        ready=result["ready"],
        issues=result["issues"],
        beats=result["beats"],
    )


@router.post("/api/v1/run-harness", response_model=RunHarnessResponse, tags=["pipeline"])
async def run_harness_endpoint(request: RunHarnessRequest) -> RunHarnessResponse:
    """Run the full validation harness on a brief/contract."""
    try:
        stages = run_harness(request.brief, options=request.options)
        all_passed = all(s.get("passed", False) for s in stages)
        summary = harness_summary(stages)
    except ContractError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except UsageError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return RunHarnessResponse(stages=stages, all_passed=all_passed, summary=summary)


@router.post("/api/v1/production-plan", response_model=ProductionPlanResponse, tags=["pipeline"])
async def production_plan(request: ProductionPlanRequest) -> ProductionPlanResponse:
    """Generate a production plan from a normalized contract."""
    try:
        stages = production_plan_from_contract(request.contract)
    except ContractError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except UsageError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return ProductionPlanResponse(stages=stages)


@router.post("/api/v1/route-agent", response_model=RouteAgentResponse, tags=["pipeline"])
async def route_agent(request: RouteAgentRequest) -> RouteAgentResponse:
    """Derive routing requirements from a brief and select an agent."""
    try:
        requirements = requirements_from_brief(request.brief)
        decision = route(requirements)
    except ContractError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except UsageError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return RouteAgentResponse(requirements=requirements, decision=decision)


@router.post("/api/v1/plan-series", response_model=PlanSeriesResponse, tags=["pipeline"])
async def plan_series(request: PlanSeriesRequest) -> PlanSeriesResponse:
    """Plan a multi-episode series from a base brief."""
    try:
        episodes = episode_briefs(request.brief, request.episode_count)
    except ContractError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except UsageError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return PlanSeriesResponse(episodes=episodes)


@router.post("/api/v1/submit-local", response_model=SubmitLocalResponse, tags=["pipeline"])
async def submit_local_endpoint(request: SubmitLocalRequest) -> SubmitLocalResponse:
    """Submit a payload to a local LLM for storyboard generation."""
    try:
        result = submit_local(
            request.payload,
            llm_cmd=request.llm_cmd,
            timeout=request.timeout,
        )
    except ContractError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except UsageError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except OSError as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    return SubmitLocalResponse(result=result)
