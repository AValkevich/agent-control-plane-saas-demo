from __future__ import annotations

import argparse
import json
from dataclasses import asdict

from agent_control_plane_demo.application.service import ControlPlaneService
from agent_control_plane_demo.domain.models import AgentRole, Evidence
from agent_control_plane_demo.infrastructure.memory import InMemoryControlPlaneRepository
from agent_control_plane_demo.infrastructure.seed import seed_demo


def build_service() -> ControlPlaneService:
    repository = InMemoryControlPlaneRepository()
    service = ControlPlaneService(repository)
    seed_demo(service)
    return service


def main() -> None:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("seed")
    dispatch = subparsers.add_parser("dispatch")
    dispatch.add_argument("--role", choices=[role.value for role in AgentRole], required=True)
    result = subparsers.add_parser("result")
    result.add_argument("task_id")
    result.add_argument("--complete", action="store_true")
    subparsers.add_parser("snapshot")
    args = parser.parse_args()

    service = build_service()

    if args.command == "seed":
        payload = [asdict(task) for task in service.list_tasks(project_key="demo")]
    elif args.command == "dispatch":
        task = service.dispatch_next(project_key="demo", role=AgentRole(args.role))
        payload = None if task is None else asdict(task)
    elif args.command == "result":
        task = service.submit_result(
            task_id=args.task_id,
            summary="Demo result submitted by a mock agent.",
            evidence=[Evidence(kind="test", summary="dashboard slice test evidence", ref="local-demo")],
            complete=args.complete,
        )
        payload = asdict(task)
    else:
        payload = service.snapshot(project_key="demo").as_dict()

    print(json.dumps(payload, default=str, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
