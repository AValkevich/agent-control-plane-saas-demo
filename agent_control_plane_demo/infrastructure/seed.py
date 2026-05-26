from __future__ import annotations

from agent_control_plane_demo.application.service import ControlPlaneService
from agent_control_plane_demo.domain.models import AgentRole, PipelineStage


def seed_demo(service: ControlPlaneService) -> dict[str, str]:
    project = service.create_project(
        key="demo",
        name="Demo Agent SaaS",
        description="Fictional workspace for coordinating AI-agent delivery.",
    )

    for role in AgentRole:
        service.register_agent(role=role, label=f"{role.value.title()} lane")

    intake = service.create_task(
        project_key=project.key,
        title="Compile operator request",
        goal="Turn a broad operator request into a bounded execution packet.",
        stage=PipelineStage.INTAKE,
        assignee_role=AgentRole.INTAKE,
        acceptance_criteria=["compiled request"],
    )
    plan = service.create_task(
        project_key=project.key,
        title="Draft implementation plan",
        goal="Split the request into a small dependency-aware task queue.",
        stage=PipelineStage.PLAN,
        assignee_role=AgentRole.ARCHITECT,
        dependency_ids=[intake.id],
        acceptance_criteria=["task queue"],
    )
    execute = service.create_task(
        project_key=project.key,
        title="Build dashboard slice",
        goal="Implement the smallest useful UI/API slice and attach evidence.",
        stage=PipelineStage.EXECUTE,
        assignee_role=AgentRole.WORKER,
        dependency_ids=[plan.id],
        acceptance_criteria=["dashboard slice", "test evidence"],
    )

    return {"project_key": project.key, "intake": intake.id, "plan": plan.id, "execute": execute.id}
