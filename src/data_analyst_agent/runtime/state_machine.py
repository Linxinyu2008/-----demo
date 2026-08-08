from data_analyst_agent.domain.models import TaskState, TaskStatus, utc_now

ALLOWED_TRANSITIONS: dict[TaskStatus, set[TaskStatus]] = {
    TaskStatus.RECEIVED: {TaskStatus.DATA_INSPECTION, TaskStatus.CANCELLED, TaskStatus.FAILED},
    TaskStatus.DATA_INSPECTION: {
        TaskStatus.PROBLEM_FORMULATION,
        TaskStatus.NEEDS_USER_INPUT,
        TaskStatus.BLOCKED,
        TaskStatus.FAILED,
        TaskStatus.CANCELLED,
    },
    TaskStatus.PROBLEM_FORMULATION: {
        TaskStatus.NEEDS_USER_INPUT,
        TaskStatus.PLANNING,
        TaskStatus.BLOCKED,
        TaskStatus.CANCELLED,
    },
    TaskStatus.NEEDS_USER_INPUT: {
        TaskStatus.PROBLEM_FORMULATION,
        TaskStatus.PLANNING,
        TaskStatus.METHOD_SELECTION,
        TaskStatus.CANCELLED,
        TaskStatus.BLOCKED,
    },
    TaskStatus.PLANNING: {
        TaskStatus.METHOD_SELECTION,
        TaskStatus.NEEDS_USER_INPUT,
        TaskStatus.BLOCKED,
        TaskStatus.CANCELLED,
    },
    TaskStatus.METHOD_SELECTION: {
        TaskStatus.EXECUTION,
        TaskStatus.NEEDS_USER_INPUT,
        TaskStatus.BLOCKED,
        TaskStatus.CANCELLED,
    },
    TaskStatus.EXECUTION: {
        TaskStatus.DIAGNOSTICS,
        TaskStatus.VALIDATION,
        TaskStatus.NEEDS_USER_INPUT,
        TaskStatus.FAILED,
        TaskStatus.CANCELLED,
    },
    TaskStatus.DIAGNOSTICS: {
        TaskStatus.EXECUTION,
        TaskStatus.VALIDATION,
        TaskStatus.NEEDS_USER_INPUT,
        TaskStatus.FAILED,
        TaskStatus.CANCELLED,
    },
    TaskStatus.VALIDATION: {
        TaskStatus.REPORTING,
        TaskStatus.EXECUTION,
        TaskStatus.PARTIALLY_COMPLETED,
        TaskStatus.FAILED,
        TaskStatus.CANCELLED,
    },
    TaskStatus.REPORTING: {
        TaskStatus.COMPLETED,
        TaskStatus.PARTIALLY_COMPLETED,
        TaskStatus.FAILED,
        TaskStatus.CANCELLED,
    },
    TaskStatus.COMPLETED: set(),
    TaskStatus.PARTIALLY_COMPLETED: set(),
    TaskStatus.BLOCKED: set(),
    TaskStatus.FAILED: set(),
    TaskStatus.CANCELLED: set(),
}


class InvalidStateTransition(ValueError):
    pass


def transition(task: TaskState, target: TaskStatus) -> TaskState:
    if target == task.status:
        return task
    if target not in ALLOWED_TRANSITIONS[task.status]:
        raise InvalidStateTransition(f"Cannot transition from {task.status} to {target}")
    task.status = target
    task.updated_at = utc_now()
    return task

