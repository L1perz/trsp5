import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage
from app.websocket_manager import room_manager


@pytest.fixture(autouse=True)
def clear_data():
    storage.clear()
    room_manager.clear()


@pytest.fixture
def client():
    return TestClient(app)


def create_task(client, user_id=10, role="user", status="todo"):
    return client.post(
        "/tasks",
        json={"title": "Обычная задача", "status": status, "priority": 3},
        headers={"X-User-Id": str(user_id), "X-User-Role": role},
    )


def test_users_me_returns_current_user(client):
    response = client.get("/users/me", headers={"X-User-Id": "10", "X-User-Role": "admin"})

    assert response.status_code == 200
    assert response.json() == {"id": 10, "role": "admin"}


def test_user_without_header_gets_401(client):
    response = client.get("/users/me")

    assert response.status_code == 401


def test_regular_user_gets_403_on_admin_stats(client):
    response = client.get("/admin/stats", headers={"X-User-Id": "10"})

    assert response.status_code == 403


def test_admin_gets_stats_for_all_tasks(client):
    create_task(client, user_id=10, status="todo")
    create_task(client, user_id=20, status="done")
    create_task(client, user_id=20, status="done")

    response = client.get(
        "/admin/stats",
        headers={"X-User-Id": "1", "X-User-Role": "admin"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "total_tasks": 3,
        "by_status": {"todo": 1, "in_progress": 0, "done": 2},
    }


def test_regular_user_cannot_delete_foreign_task(client):
    task_id = create_task(client, user_id=20).json()["id"]

    response = client.delete(f"/tasks/{task_id}", headers={"X-User-Id": "10"})

    assert response.status_code == 403


def test_admin_can_delete_foreign_task(client):
    task_id = create_task(client, user_id=20).json()["id"]

    response = client.delete(
        f"/admin/tasks/{task_id}",
        headers={"X-User-Id": "1", "X-User-Role": "admin"},
    )

    assert response.status_code == 204


def test_swagger_groups_routes_by_tags(client):
    schema = client.get("/openapi.json").json()
    tags = {
        tag
        for path_data in schema["paths"].values()
        for operation in path_data.values()
        for tag in operation.get("tags", [])
    }

    assert {"tasks", "users", "admin"}.issubset(tags)
