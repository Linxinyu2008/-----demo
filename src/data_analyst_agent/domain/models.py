from datetime import UTC, datetime
from enum import StrEnum
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field


def utc_now() -> datetime:
    return datetime.now(UTC)


class TaskStatus(StrEnum):
    RECEIVED = "received"
    DATA_INSPECTION = "data_inspection"
    PROBLEM_FORMULATION = "problem_formulation"
    NEEDS_USER_INPUT = "needs_user_input"
    PLANNING = "planning"
    METHOD_SELECTION = "method_selection"
    EXECUTION = "execution"
    DIAGNOSTICS = "diagnostics"
    VALIDATION = "validation"
    REPORTING = "reporting"
    COMPLETED = "completed"
    PARTIALLY_COMPLETED = "partially_completed"
    BLOCKED = "blocked"
    FAILED = "failed"
    CANCELLED = "cancelled"


class AgentAction(StrEnum):
    INSPECT_DATA = "inspect_data"
    DEFINE_METRIC = "define_metric"
    BUILD_STATISTICAL_TASK = "build_statistical_task"
    LIST_CANDIDATE_METHODS = "list_candidate_methods"
    REQUEST_USER_CONFIRMATION = "request_user_confirmation"
    EXECUTE_SQL = "execute_sql"
    RUN_REGISTERED_METHOD = "run_registered_method"
    RUN_DIAGNOSTIC = "run_diagnostic"
    RUN_SENSITIVITY_ANALYSIS = "run_sensitivity_analysis"
    VALIDATE_RESULT = "validate_result"
    CREATE_CHART = "create_chart"
    GENERATE_REPORT = "generate_report"
    MARK_COMPLETED = "mark_completed"
    MARK_PARTIALLY_COMPLETED = "mark_partially_completed"
    MARK_BLOCKED = "mark_blocked"
    MARK_FAILED = "mark_failed"


class ColumnProfile(BaseModel):
    name: str
    dtype: str
    missing_count: int
    missing_rate: float
    unique_count: int
    sensitive_candidate: bool = False
    examples: list[Any] = Field(default_factory=list)


class DatasetProfile(BaseModel):
    rows: int
    columns: int
    duplicate_rows: int
    sampled: bool = False
    sheet_name: str | None = None
    column_profiles: list[ColumnProfile] = Field(default_factory=list)


class DataSource(BaseModel):
    source_id: str = Field(default_factory=lambda: f"src_{uuid4().hex[:12]}")
    original_name: str
    stored_name: str
    media_type: str | None = None
    size_bytes: int
    sha256: str
    created_at: datetime = Field(default_factory=utc_now)
    profile: DatasetProfile | None = None


class TaskEvent(BaseModel):
    event_id: str = Field(default_factory=lambda: f"evt_{uuid4().hex[:12]}")
    event_type: str
    message: str
    created_at: datetime = Field(default_factory=utc_now)
    details: dict[str, Any] = Field(default_factory=dict)


class TaskState(BaseModel):
    task_id: str = Field(default_factory=lambda: f"task_{uuid4().hex[:12]}")
    status: TaskStatus = TaskStatus.RECEIVED
    objective: str
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)
    data_sources: list[DataSource] = Field(default_factory=list)
    confirmed_decisions: list[dict[str, Any]] = Field(default_factory=list)
    pending_questions: list[dict[str, Any]] = Field(default_factory=list)
    active_results: list[dict[str, Any]] = Field(default_factory=list)
    invalidated_results: list[dict[str, Any]] = Field(default_factory=list)
    events: list[TaskEvent] = Field(default_factory=list)


class CreateTaskRequest(BaseModel):
    objective: str = Field(min_length=3, max_length=4000)


class AgentDecision(BaseModel):
    current_state: TaskStatus
    current_goal: str
    next_action: AgentAction
    action_input: dict[str, Any] = Field(default_factory=dict)
    reason_code: str
    requires_user_confirmation: bool
    expected_state_after_action: TaskStatus | None = None


class HealthResponse(BaseModel):
    status: str
    model: str
    api_key_configured: bool

