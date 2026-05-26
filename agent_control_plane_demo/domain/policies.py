from __future__ import annotations

from agent_control_plane_demo.domain.models import Agent, Evidence, Task, TaskStatus


def dependencies_are_done(task: Task, tasks_by_id: dict[str, Task]) -> bool:
    return all(tasks_by_id[dependency_id].status == TaskStatus.DONE for dependency_id in task.dependency_ids)


def task_is_dispatchable(task: Task, *, agent: Agent, tasks_by_id: dict[str, Task]) -> bool:
    if task.status != TaskStatus.READY:
        return False
    if task.assignee_role is not None and task.assignee_role != agent.role:
        return False
    return dependencies_are_done(task, tasks_by_id)


def sort_dispatchable(tasks: list[Task]) -> list[Task]:
    return sorted(tasks, key=lambda task: (task.stage.value, task.created_at, task.id))


def result_has_acceptance_evidence(task: Task, evidence: list[Evidence]) -> bool:
    if not task.acceptance_criteria:
        return bool(evidence)

    evidence_text = " ".join(f"{item.kind} {item.summary} {item.ref}" for item in evidence).lower()
    return all(criteria.lower() in evidence_text for criteria in task.acceptance_criteria)
