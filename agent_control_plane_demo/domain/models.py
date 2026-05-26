from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import StrEnum
from uuid import uuid4


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid4().hex[:12]}"


class AgentRole(StrEnum):
    INTAKE = "intake"
    ARCHITECT = "architect"
    WORKER = "worker"
    REVIEWER = "reviewer"


class TaskStatus(StrEnum):
    READY = "ready"
    CLAIMED = "claimed"
    IN_PROGRESS = "in_progress"
    REVIEW = "review"
    BLOCKED = "blocked"
    DONE = "done"


class PipelineStage(StrEnum):
    INTAKE = "intake"
    PLAN = "plan"
    EXECUTE = "execute"
    REVIEW = "review"
    BLOCKED = "blocked"
    DONE = "done"


@dataclass(slots=True)
class Project:
    key: str
    name: str
    description: str
    id: str = field(default_factory=lambda: new_id("project"))
    created_at: datetime = field(default_factory=utcnow)


@dataclass(slots=True)
class Agent:
    role: AgentRole
    label: str
    id: str = field(default_factory=lambda: new_id("agent"))
    active: bool = True


@dataclass(slots=True)
class Evidence:
    kind: str
    summary: str
    ref: str
    created_at: datetime = field(default_factory=utcnow)


@dataclass(slots=True)
class Task:
    project_id: str
    title: str
    goal: str
    stage: PipelineStage
    assignee_role: AgentRole | None = None
    dependency_ids: list[str] = field(default_factory=list)
    acceptance_criteria: list[str] = field(default_factory=list)
    id: str = field(default_factory=lambda: new_id("task"))
    status: TaskStatus = TaskStatus.READY
    claimed_by_agent_id: str | None = None
    evidence: list[Evidence] = field(default_factory=list)
    result_summary: str | None = None
    created_at: datetime = field(default_factory=utcnow)
    updated_at: datetime = field(default_factory=utcnow)

    def touch(self) -> None:
        self.updated_at = utcnow()
