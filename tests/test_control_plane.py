from __future__ import annotations

import unittest

from agent_control_plane_demo.application.service import ControlPlaneService
from agent_control_plane_demo.domain.models import AgentRole, Evidence, TaskStatus
from agent_control_plane_demo.infrastructure.memory import InMemoryControlPlaneRepository
from agent_control_plane_demo.infrastructure.seed import seed_demo


class ControlPlaneTests(unittest.TestCase):
    def setUp(self) -> None:
        self.service = ControlPlaneService(InMemoryControlPlaneRepository())
        self.ids = seed_demo(self.service)

    def test_dispatch_respects_dependencies(self) -> None:
        worker_task = self.service.dispatch_next(project_key="demo", role=AgentRole.WORKER)
        self.assertIsNone(worker_task)

        intake = self.service.dispatch_next(project_key="demo", role=AgentRole.INTAKE)
        self.assertIsNotNone(intake)
        assert intake is not None
        self.service.submit_result(
            task_id=intake.id,
            summary="compiled request ready",
            evidence=[Evidence(kind="note", summary="compiled request", ref="demo://intake")],
            complete=True,
        )

        architect_task = self.service.dispatch_next(project_key="demo", role=AgentRole.ARCHITECT)
        self.assertIsNotNone(architect_task)
        self.assertEqual(architect_task.id, self.ids["plan"])

    def test_completion_requires_acceptance_evidence(self) -> None:
        intake = self.service.dispatch_next(project_key="demo", role=AgentRole.INTAKE)
        assert intake is not None

        result = self.service.submit_result(
            task_id=intake.id,
            summary="claim complete without matching evidence",
            evidence=[Evidence(kind="note", summary="generic note", ref="demo://note")],
            complete=True,
        )

        self.assertEqual(result.status, TaskStatus.REVIEW)

    def test_snapshot_surfaces_current_step(self) -> None:
        snapshot = self.service.snapshot(project_key="demo")

        self.assertEqual(snapshot.project_key, "demo")
        self.assertEqual(snapshot.ready_count, 3)
        self.assertIn("Dispatch next task", snapshot.current_step)


if __name__ == "__main__":
    unittest.main()
