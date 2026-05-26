from __future__ import annotations

from dataclasses import asdict

from pydantic import BaseModel

from agent_control_plane_demo.application.service import ControlPlaneService
from agent_control_plane_demo.domain.models import AgentRole, Evidence
from agent_control_plane_demo.infrastructure.memory import InMemoryControlPlaneRepository
from agent_control_plane_demo.infrastructure.seed import seed_demo

try:
    from fastapi import FastAPI, HTTPException
except ImportError as exc:  # pragma: no cover
    raise RuntimeError('Install API dependencies with: pip install -e ".[api]"') from exc


class ResultIn(BaseModel):
    summary: str
    complete: bool = False
    evidence: list[dict[str, str]] = []


repository = InMemoryControlPlaneRepository()
service = ControlPlaneService(repository)
seed_demo(service)
app = FastAPI(title="Agent Control Plane SaaS Demo")


@app.get("/projects/{project_key}/overview")
def project_overview(project_key: str) -> dict:
    try:
        return service.snapshot(project_key=project_key).as_dict()
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/projects/{project_key}/tasks")
def project_tasks(project_key: str) -> list[dict]:
    try:
        return [asdict(task) for task in service.list_tasks(project_key=project_key)]
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/projects/{project_key}/dispatch")
def dispatch(project_key: str, role: AgentRole) -> dict | None:
    try:
        task = service.dispatch_next(project_key=project_key, role=role)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return None if task is None else asdict(task)


@app.post("/tasks/{task_id}/results")
def submit_result(task_id: str, payload: ResultIn) -> dict:
    try:
        task = service.submit_result(
            task_id=task_id,
            summary=payload.summary,
            complete=payload.complete,
            evidence=[Evidence(**item) for item in payload.evidence],
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return asdict(task)
