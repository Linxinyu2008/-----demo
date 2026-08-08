import hashlib
from pathlib import Path
from typing import Annotated
from uuid import uuid4

from fastapi import FastAPI, File, HTTPException, UploadFile, status

from data_analyst_agent.core.config import get_settings
from data_analyst_agent.domain.models import (
    CreateTaskRequest,
    DataSource,
    HealthResponse,
    TaskEvent,
    TaskState,
    TaskStatus,
)
from data_analyst_agent.runtime.agent_loop import ControlledAgentLoop
from data_analyst_agent.runtime.state_machine import InvalidStateTransition, transition
from data_analyst_agent.services.data_profiler import (
    SUPPORTED_EXTENSIONS,
    UnsupportedDataSourceError,
    profile_dataset,
)
from data_analyst_agent.services.task_store import JsonTaskStore, TaskNotFoundError

settings = get_settings()
store = JsonTaskStore(settings.data_analyst_storage_dir)
agent_loop = ControlledAgentLoop()
app = FastAPI(title="Data Analyst Agent API", version="0.1.0")


def _load_task_or_404(task_id: str) -> TaskState:
    try:
        return store.load(task_id)
    except (TaskNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=404, detail="Task not found") from exc


def _quarantine_failed_upload(task_id: str, path: Path) -> None:
    """Keep incomplete uploads recoverable instead of deleting them."""
    if not path.exists():
        return
    failed_dir = store.task_dir(task_id) / "failed_sources"
    failed_dir.mkdir(parents=True, exist_ok=True)
    path.replace(failed_dir / f"{path.name}.failed")


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        model=settings.deepseek_model,
        api_key_configured=settings.api_key_configured,
    )


@app.post("/api/tasks", response_model=TaskState, status_code=status.HTTP_201_CREATED)
def create_task(request: CreateTaskRequest) -> TaskState:
    return store.create(request.objective)


@app.get("/api/tasks", response_model=list[TaskState])
def list_tasks() -> list[TaskState]:
    return store.list()


@app.get("/api/tasks/{task_id}", response_model=TaskState)
def get_task(task_id: str) -> TaskState:
    return _load_task_or_404(task_id)


@app.get("/api/tasks/{task_id}/next-decision")
def get_next_decision(task_id: str) -> dict:
    task = _load_task_or_404(task_id)
    return agent_loop.next_safe_decision(task).model_dump(mode="json")


@app.post("/api/tasks/{task_id}/sources", response_model=TaskState)
async def upload_source(task_id: str, file: Annotated[UploadFile, File()]) -> TaskState:
    task = _load_task_or_404(task_id)
    if task.status not in {TaskStatus.RECEIVED, TaskStatus.DATA_INSPECTION}:
        raise HTTPException(status_code=409, detail="Task is not accepting data sources")

    original_name = Path(file.filename or "uploaded-data").name
    extension = Path(original_name).suffix.lower()
    if extension not in SUPPORTED_EXTENSIONS:
        raise HTTPException(status_code=415, detail="Only CSV, Excel, and Parquet are supported")

    if task.status == TaskStatus.RECEIVED:
        transition(task, TaskStatus.DATA_INSPECTION)
        store.save(task)

    source_id = f"src_{uuid4().hex[:12]}"
    source_dir = store.task_dir(task.task_id) / "sources"
    source_dir.mkdir(parents=True, exist_ok=True)
    destination = source_dir / f"{source_id}{extension}"
    digest = hashlib.sha256()
    size_bytes = 0

    try:
        with destination.open("xb") as output:
            while chunk := await file.read(1024 * 1024):
                size_bytes += len(chunk)
                if size_bytes > settings.max_upload_bytes:
                    raise HTTPException(status_code=413, detail="Uploaded file exceeds size limit")
                digest.update(chunk)
                output.write(chunk)

        profile = profile_dataset(destination)
    except HTTPException:
        _quarantine_failed_upload(task.task_id, destination)
        raise
    except (OSError, ValueError, UnsupportedDataSourceError) as exc:
        _quarantine_failed_upload(task.task_id, destination)
        task.events.append(
            TaskEvent(event_type="data_profile_failed", message="数据文件读取或画像失败。")
        )
        store.save(task)
        raise HTTPException(status_code=422, detail=f"Could not profile data: {exc}") from exc
    finally:
        await file.close()

    task.data_sources.append(
        DataSource(
            source_id=source_id,
            original_name=original_name,
            stored_name=destination.name,
            media_type=file.content_type,
            size_bytes=size_bytes,
            sha256=digest.hexdigest(),
            profile=profile,
        )
    )
    task.events.append(
        TaskEvent(
            event_type="data_profile_completed",
            message="数据源已保存只读副本并完成基础画像。",
            details={"source_id": source_id, "sha256": digest.hexdigest()},
        )
    )
    transition(task, TaskStatus.PROBLEM_FORMULATION)
    store.save(task)
    return task


@app.post("/api/tasks/{task_id}/cancel", response_model=TaskState)
def cancel_task(task_id: str) -> TaskState:
    task = _load_task_or_404(task_id)
    try:
        transition(task, TaskStatus.CANCELLED)
    except InvalidStateTransition as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    task.events.append(TaskEvent(event_type="task_cancelled", message="任务已由用户取消。"))
    store.save(task)
    return task
