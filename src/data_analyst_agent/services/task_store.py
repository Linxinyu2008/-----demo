import json
from pathlib import Path

from data_analyst_agent.domain.models import TaskEvent, TaskState, utc_now


class TaskNotFoundError(FileNotFoundError):
    pass


class JsonTaskStore:
    def __init__(self, storage_root: Path) -> None:
        self.storage_root = storage_root.resolve()
        self.tasks_root = self.storage_root / "tasks"
        self.tasks_root.mkdir(parents=True, exist_ok=True)

    def task_dir(self, task_id: str) -> Path:
        if not task_id.startswith("task_") or not task_id.replace("_", "").isalnum():
            raise ValueError("Invalid task id")
        return self.tasks_root / task_id

    def create(self, objective: str) -> TaskState:
        task = TaskState(objective=objective)
        task.events.append(TaskEvent(event_type="task_created", message="分析任务已创建。"))
        self.save(task)
        return task

    def save(self, task: TaskState) -> None:
        task.updated_at = utc_now()
        directory = self.task_dir(task.task_id)
        directory.mkdir(parents=True, exist_ok=True)
        destination = directory / "task.json"
        temporary = directory / "task.json.tmp"
        temporary.write_text(
            json.dumps(task.model_dump(mode="json"), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        temporary.replace(destination)

    def load(self, task_id: str) -> TaskState:
        path = self.task_dir(task_id) / "task.json"
        if not path.exists():
            raise TaskNotFoundError(task_id)
        return TaskState.model_validate_json(path.read_text(encoding="utf-8"))

    def list(self) -> list[TaskState]:
        tasks: list[TaskState] = []
        for path in self.tasks_root.glob("task_*/task.json"):
            try:
                tasks.append(TaskState.model_validate_json(path.read_text(encoding="utf-8")))
            except (OSError, ValueError):
                continue
        return sorted(tasks, key=lambda item: item.updated_at, reverse=True)

