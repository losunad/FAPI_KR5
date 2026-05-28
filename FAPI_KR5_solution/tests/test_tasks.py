def task_payload(title="Подготовить тесты", status="todo", priority=4):
    return {"title": title, "description": "Описание задачи", "status": status, "priority": priority}


def test_create_task_success(client, user_headers):
    r = client.post("/tasks", json=task_payload(), headers=user_headers)
    assert r.status_code == 201
    data = r.json()
    assert data["id"] == 1
    assert data["owner_id"] == 10


def test_short_title_422(client, user_headers):
    r = client.post("/tasks", json=task_payload(title="ab"), headers=user_headers)
    assert r.status_code == 422


def test_missing_user_header_401(client):
    r = client.get("/tasks")
    assert r.status_code == 401


def test_user_sees_only_own_tasks(client):
    client.post("/tasks", json=task_payload(title="Задача user 10"), headers={"X-User-Id": "10"})
    client.post("/tasks", json=task_payload(title="Задача user 20"), headers={"X-User-Id": "20"})
    r = client.get("/tasks", headers={"X-User-Id": "10"})
    assert r.status_code == 200
    assert len(r.json()) == 1
    assert r.json()[0]["owner_id"] == 10


def test_filter_by_status_and_min_priority(client, user_headers):
    client.post("/tasks", json=task_payload(title="Todo high", status="todo", priority=5), headers=user_headers)
    client.post("/tasks", json=task_payload(title="Done low", status="done", priority=1), headers=user_headers)
    r = client.get("/tasks?status=todo&min_priority=4", headers=user_headers)
    assert r.status_code == 200
    assert len(r.json()) == 1
    assert r.json()[0]["title"] == "Todo high"


def test_update_status_success(client, user_headers):
    task_id = client.post("/tasks", json=task_payload(), headers=user_headers).json()["id"]
    r = client.patch(f"/tasks/{task_id}/status", json={"status": "done"}, headers=user_headers)
    assert r.status_code == 200
    assert r.json()["status"] == "done"


def test_foreign_or_missing_task_404(client):
    task_id = client.post("/tasks", json=task_payload(), headers={"X-User-Id": "10"}).json()["id"]
    assert client.get(f"/tasks/{task_id}", headers={"X-User-Id": "20"}).status_code == 404
    assert client.get("/tasks/999", headers={"X-User-Id": "10"}).status_code == 404


def test_delete_success(client, user_headers):
    task_id = client.post("/tasks", json=task_payload(), headers=user_headers).json()["id"]
    r = client.delete(f"/tasks/{task_id}", headers=user_headers)
    assert r.status_code == 204
    assert client.get(f"/tasks/{task_id}", headers=user_headers).status_code == 404


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"
