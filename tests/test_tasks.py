from fastapi.testclient import TestClient


def test_create_and_get_task_and_logs(client: TestClient) -> None:
    response = client.post(
        "/tasks",
        json={
            "title": "Write FastAPI tests",
            "description": "Cover CRUD and Mongo logs",
            "priority": "high",
            "completed": False,
        },
    )
    assert response.status_code == 201
    created = response.json()
    task_id = created["id"]
    assert created["title"] == "Write FastAPI tests"
    assert created["priority"] == "high"

    get_res = client.get(f"/tasks/{task_id}")
    assert get_res.status_code == 200
    assert get_res.json()["id"] == task_id

    logs_res = client.get(f"/logs?task_id={task_id}")
    assert logs_res.status_code == 200
    logs = logs_res.json()
    assert len(logs) == 1
    assert logs[0]["action"] == "CREATED"
    assert logs[0]["task_id"] == task_id


def test_filter_tasks(client: TestClient) -> None:
    client.post("/tasks", json={"title": "Task Low", "priority": "low", "completed": True})
    client.post("/tasks", json={"title": "Task High", "priority": "high", "completed": False})

    res = client.get("/tasks?completed=false&priority=high")
    assert res.status_code == 200
    items = res.json()
    assert len(items) == 1
    assert items[0]["title"] == "Task High"


def test_validation_error_returns_422(client: TestClient) -> None:
    res = client.post("/tasks", json={"title": "x", "priority": "invalid_priority"})
    assert res.status_code == 422


def test_update_and_delete_task(client: TestClient) -> None:
    created = client.post("/tasks", json={"title": "Initial title", "priority": "medium"}).json()
    task_id = created["id"]

    upd_res = client.put(f"/tasks/{task_id}", json={"completed": True, "priority": "low"})
    assert upd_res.status_code == 200
    assert upd_res.json()["completed"] is True
    assert upd_res.json()["priority"] == "low"

    del_res = client.delete(f"/tasks/{task_id}")
    assert del_res.status_code == 204

    not_found = client.get(f"/tasks/{task_id}")
    assert not_found.status_code == 404

    logs = client.get(f"/logs?task_id={task_id}").json()
    actions = [entry["action"] for entry in logs]
    assert "CREATED" in actions
    assert "UPDATED" in actions
    assert "DELETED" in actions