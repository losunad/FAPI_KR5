def payload(title, status="todo", priority=3):
    return {"title": title, "description": None, "status": status, "priority": priority}


def test_users_me(client):
    r = client.get("/users/me", headers={"X-User-Id": "10", "X-User-Role": "user"})
    assert r.status_code == 200
    assert r.json() == {"id": 10, "role": "user"}


def test_users_me_without_header_401(client):
    assert client.get("/users/me").status_code == 401


def test_user_cannot_open_admin_stats(client):
    r = client.get("/admin/stats", headers={"X-User-Id": "10", "X-User-Role": "user"})
    assert r.status_code == 403


def test_admin_gets_all_stats(client):
    client.post("/tasks", json=payload("Первая задача", "todo"), headers={"X-User-Id": "10"})
    client.post("/tasks", json=payload("Вторая задача", "done"), headers={"X-User-Id": "20"})
    r = client.get("/admin/stats", headers={"X-User-Id": "1", "X-User-Role": "admin"})
    assert r.status_code == 200
    assert r.json()["total_tasks"] == 2
    assert r.json()["by_status"]["todo"] == 1
    assert r.json()["by_status"]["done"] == 1


def test_user_cannot_delete_foreign_task_via_tasks(client):
    task_id = client.post("/tasks", json=payload("Чужая задача"), headers={"X-User-Id": "20"}).json()["id"]
    r = client.delete(f"/tasks/{task_id}", headers={"X-User-Id": "10"})
    assert r.status_code == 404


def test_admin_can_delete_foreign_task(client):
    task_id = client.post("/tasks", json=payload("Чужая задача"), headers={"X-User-Id": "20"}).json()["id"]
    r = client.delete(f"/admin/tasks/{task_id}", headers={"X-User-Id": "1", "X-User-Role": "admin"})
    assert r.status_code == 204


def test_swagger_tags_present(client):
    schema = client.get("/openapi.json").json()
    tags = {tag for path in schema["paths"].values() for method in path.values() for tag in method.get("tags", [])}
    assert {"tasks", "users", "admin"}.issubset(tags)
