from pathlib import Path

from fastapi.testclient import TestClient

from data_analyst_agent.api import main as api_main
from data_analyst_agent.services.task_store import JsonTaskStore


def test_create_upload_and_profile_real_csv(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(api_main, "store", JsonTaskStore(tmp_path))
    client = TestClient(api_main.app)

    created = client.post("/api/tasks", json={"objective": "比较A组和B组的数值差异"})
    assert created.status_code == 201
    task_id = created.json()["task_id"]

    uploaded = client.post(
        f"/api/tasks/{task_id}/sources",
        files={"file": ("groups.csv", b"group,value\nA,1\nA,2\nB,4\n", "text/csv")},
    )

    assert uploaded.status_code == 200
    task = uploaded.json()
    assert task["status"] == "problem_formulation"
    assert task["data_sources"][0]["profile"]["rows"] == 3
    assert task["data_sources"][0]["profile"]["columns"] == 2
    assert len(task["data_sources"][0]["sha256"]) == 64


def test_health_never_returns_api_key() -> None:
    client = TestClient(api_main.app)
    response = client.get("/health")

    assert response.status_code == 200
    assert "api_key" not in response.json()
    assert "api_key_configured" in response.json()
