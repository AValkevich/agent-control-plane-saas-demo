from __future__ import annotations

from agent_control_plane_demo.domain.models import Agent, Project, Task


class InMemoryControlPlaneRepository:
    def __init__(self) -> None:
        self.projects: dict[str, Project] = {}
        self.agents: dict[str, Agent] = {}
        self.tasks: dict[str, Task] = {}

    def save_project(self, project: Project) -> Project:
        self.projects[project.id] = project
        return project

    def get_project_by_key(self, key: str) -> Project | None:
        return next((project for project in self.projects.values() if project.key == key), None)

    def save_agent(self, agent: Agent) -> Agent:
        self.agents[agent.id] = agent
        return agent

    def list_agents(self) -> list[Agent]:
        return list(self.agents.values())

    def save_task(self, task: Task) -> Task:
        self.tasks[task.id] = task
        return task

    def get_task(self, task_id: str) -> Task | None:
        return self.tasks.get(task_id)

    def list_tasks(self, *, project_id: str) -> list[Task]:
        return [task for task in self.tasks.values() if task.project_id == project_id]
