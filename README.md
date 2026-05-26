# Agent Control Plane SaaS Demo

Portfolio-safe demo of a lightweight SaaS control plane for coordinating AI agents.

This repository is a sanitized portfolio fork of a real production R&D project.
It keeps the architectural idea and operating model, but replaces all internal
runtime code, real infrastructure details, customer data, agent prompts,
credentials, deployment scripts, and external LLM calls with deterministic
mocks and local demo data.

## What it demonstrates

- project-level control plane for AI-agent execution;
- role-based agent lanes: intake, architect, worker, reviewer;
- task queue with dependencies and deterministic dispatch;
- stage model for operator visibility: intake, plan, execute, review, blocked,
  done;
- evidence-first result acceptance;
- compact operator snapshot suitable for a dashboard or API response;
- FastAPI surface for SaaS-style integration;
- deterministic tests without external services.

## What is intentionally mocked

- No production database.
- No real agent runner.
- No chat, customer, or operator history.
- No internal hostnames, ports, tokens, or deployment topology.
- No external LLM or remote execution calls.

## Quick start

Run tests:

```bash
python3 -m unittest discover -s tests
```

Try the CLI demo:

```bash
python3 -m agent_control_plane_demo.cli seed
python3 -m agent_control_plane_demo.cli dispatch --role worker
python3 -m agent_control_plane_demo.cli snapshot
```

Run the API locally:

```bash
python3 -m pip install -e ".[api]"
uvicorn agent_control_plane_demo.api:app --reload
```

Then open:

```text
GET /projects/demo/overview
POST /projects/demo/dispatch?role=worker
POST /tasks/{task_id}/results
```

## Architecture

```text
agent_control_plane_demo/
  domain/
    models.py          Project, Agent, Task, Evidence, stage/status enums
    policies.py        dependency, dispatch, and result-acceptance rules
    repositories.py    repository contracts

  application/
    service.py         SaaS-facing use cases
    snapshots.py       operator summary/read-model builder

  infrastructure/
    memory.py          in-memory repository for demo/runtime tests
    seed.py            deterministic demo project

  api.py               FastAPI adapter
  cli.py               local demo entrypoint
```

## Example flow

1. The operator creates a project and registers role-based agent lanes.
2. Intake creates a bounded directive task.
3. Architect planning must complete before worker execution can start.
4. Worker results require evidence before a task can move to review/done.
5. The operator snapshot exposes the current stage, active blockers, and next
   dispatchable task without reading raw logs.

This mirrors the product shape of a real agent-control SaaS while keeping the
repository safe to publish and easy to inspect.
