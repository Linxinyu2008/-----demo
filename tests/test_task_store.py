from pathlib import Path

from data_analyst_agent.services.task_store import JsonTaskStore


def test_task_store_round_trip(tmp_path: Path) -> None:
    store = JsonTaskStore(tmp_path)
    created = store.create("分析配对样本的变化")
    loaded = store.load(created.task_id)

    assert loaded.task_id == created.task_id
    assert loaded.objective == created.objective
    assert loaded.events[0].event_type == "task_created"
