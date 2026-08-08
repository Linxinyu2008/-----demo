import pytest

from data_analyst_agent.domain.models import TaskState, TaskStatus
from data_analyst_agent.runtime.state_machine import InvalidStateTransition, transition


def test_received_task_can_enter_data_inspection() -> None:
    task = TaskState(objective="检查两组差异")
    transition(task, TaskStatus.DATA_INSPECTION)
    assert task.status == TaskStatus.DATA_INSPECTION


def test_task_cannot_skip_from_received_to_completed() -> None:
    task = TaskState(objective="检查两组差异")
    with pytest.raises(InvalidStateTransition):
        transition(task, TaskStatus.COMPLETED)

