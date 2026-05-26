from __future__ import annotations

from dataclasses import dataclass

from agent_control_plane_demo.domain.models import PipelineStage, Task, TaskStatus


@dataclass(frozen=True, slots=True)
class OperatorSnapshot:
    project_key: str
    current_stage: PipelineStage
    current_step: str
    blocker_summary: str | None
    ready_count: int
    review_count: int
    done_count: int

    def as_dict(self) -> dict:
        return {
            "project_key": self.project_key,
            "current_stage": self.current_stage.value,
            "current_step": self.current_step,
            "blocker_summary": self.blocker_summary,
            "ready_count": self.ready_count,
            "review_count": self.review_count,
            "done_count": self.done_count,
        }


def build_operator_snapshot(*, project_key: str, tasks: list[Task]) -> OperatorSnapshot:
    blocked = [task for task in tasks if task.status == TaskStatus.BLOCKED]
    review = [task for task in tasks if task.status == TaskStatus.REVIEW]
    active = [task for task in tasks if task.status in {TaskStatus.CLAIMED, TaskStatus.IN_PROGRESS}]
    ready = [task for task in tasks if task.status == TaskStatus.READY]
    done = [task for task in tasks if task.status == TaskStatus.DONE]

    if blocked:
        stage = PipelineStage.BLOCKED
        step = f"Resolve blocker: {blocked[0].title}"
        blocker = blocked[0].result_summary or blocked[0].goal
    elif review:
        stage = PipelineStage.REVIEW
        step = f"Review result: {review[0].title}"
        blocker = None
    elif active:
        stage = active[0].stage
        step = f"Continue active task: {active[0].title}"
        blocker = None
    elif ready:
        stage = ready[0].stage
        step = f"Dispatch next task: {ready[0].title}"
        blocker = None
    else:
        stage = PipelineStage.DONE
        step = "No open work"
        blocker = None

    return OperatorSnapshot(
        project_key=project_key,
        current_stage=stage,
        current_step=step,
        blocker_summary=blocker,
        ready_count=len(ready),
        review_count=len(review),
        done_count=len(done),
    )
