from __future__ import annotations

from agent_control_plane_demo.application.snapshots import OperatorSnapshot, build_operator_snapshot
from agent_control_plane_demo.domain.models import Agent, AgentRole, Evidence, Project, Task, TaskStatus
from agent_control_plane_demo.domain.policies import result_has_acceptance_evidence, sort_dispatchable, task_is_dispatchable
from agent_control_plane_demo.domain.repositories import ControlPlaneRepository


class ControlPlaneService:
    def __init__(self, repository: ControlPlaneRepository) -> None:
        self.repository = repository

    def create_project(self, *, key: str, name: str, description: str) -> Project:
        existing = self.repository.get_project_by_key(key)
        if existing is not None:
            return existing
        return self.repository.save_project(Project(key=key, name=name, description=description))

    def register_agent(self, *, role: AgentRole, label: str) -> Agent:
        return self.repository.save_agent(Agent(role=role, label=label))

    def create_task(
        self,
        *,
        project_key: str,
        title: str,
        goal: str,
        stage,
        assignee_role: AgentRole | None = None,
        dependency_ids: list[str] | None = None,
        acceptance_criteria: list[str] | None = None,
    ) -> Task:
        project = self._project(project_key)
        task = Task(
            project_id=project.id,
            title=title,
            goal=goal,
            stage=stage,
            assignee_role=assignee_role,
            dependency_ids=dependency_ids or [],
            acceptance_criteria=acceptance_criteria or [],
        )
        return self.repository.save_task(task)

    def dispatch_next(self, *, project_key: str, role: AgentRole) -> Task | None:
        project = self._project(project_key)
        agent = self._agent_for_role(role)
        tasks = self.repository.list_tasks(project_id=project.id)
        tasks_by_id = {task.id: task for task in tasks}
        dispatchable = [
            task for task in tasks if task_is_dispatchable(task, agent=agent, tasks_by_id=tasks_by_id)
        ]
        if not dispatchable:
            return None
        task = sort_dispatchable(dispatchable)[0]
        task.status = TaskStatus.CLAIMED
        task.claimed_by_agent_id = agent.id
        task.touch()
        return self.repository.save_task(task)

    def submit_result(
        self,
        *,
        task_id: str,
        summary: str,
        evidence: list[Evidence],
        complete: bool = False,
    ) -> Task:
        task = self.repository.get_task(task_id)
        if task is None:
            raise KeyError(f"task not found: {task_id}")

        task.result_summary = summary
        task.evidence.extend(evidence)
        task.status = TaskStatus.DONE if complete and result_has_acceptance_evidence(task, evidence) else TaskStatus.REVIEW
        task.touch()
        return self.repository.save_task(task)

    def snapshot(self, *, project_key: str) -> OperatorSnapshot:
        project = self._project(project_key)
        return build_operator_snapshot(
            project_key=project_key,
            tasks=self.repository.list_tasks(project_id=project.id),
        )

    def list_tasks(self, *, project_key: str) -> list[Task]:
        project = self._project(project_key)
        return self.repository.list_tasks(project_id=project.id)

    def _project(self, project_key: str) -> Project:
        project = self.repository.get_project_by_key(project_key)
        if project is None:
            raise KeyError(f"project not found: {project_key}")
        return project

    def _agent_for_role(self, role: AgentRole) -> Agent:
        for agent in self.repository.list_agents():
            if agent.role == role and agent.active:
                return agent
        raise KeyError(f"active agent not found for role: {role.value}")
