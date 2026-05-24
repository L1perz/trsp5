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


def create_task(client, user_id=10, **payload):
    data = {
        "title": "Подготовить тесты",
        "description": "Написать интеграционные тесты",
        "status": "todo",
        "priority": 4,
    }
    data.update(payload)
    return client.post("/tasks", json=data, headers={"X-User-Id": str(user_id)})


def test_create_task_success(client):
    response = create_task(client)

    assert response.status_code == 201
    assert response.json()["id"] == 1
    assert response.json()["owner_id"] == 10


def test_create_task_short_title_returns_422(client):
    response = create_task(client, title="ab")

    assert response.status_code == 422


def test_missing_user_header_returns_401(client):
    response = client.get("/tasks")

    assert response.status_code == 401


def test_user_sees_only_own_tasks(client):
    create_task(client, user_id=10, title="Задача первого")
    create_task(client, user_id=20, title="Задача второго")

    response = client.get("/tasks", headers={"X-User-Id": "10"})

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["owner_id"] == 10


def test_filter_tasks_by_status_and_min_priority(client):
    create_task(client, status="todo", priority=2, title="Низкий приоритет")
    create_task(client, status="done", priority=5, title="Готовая задача")
    create_task(client, status="done", priority=3, title="Средняя задача")

    response = client.get(
        "/tasks?status=done&min_priority=4",
        headers={"X-User-Id": "10"},
    )

    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "Готовая задача"


def test_update_task_status_success(client):
    task_id = create_task(client).json()["id"]

    response = client.patch(
        f"/tasks/{task_id}/status",
        json={"status": "done"},
        headers={"X-User-Id": "10"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "done"


def test_unknown_or_foreign_task_returns_404(client):
    task_id = create_task(client, user_id=20).json()["id"]

    foreign_response = client.get(f"/tasks/{task_id}", headers={"X-User-Id": "10"})
    missing_response = client.get("/tasks/999", headers={"X-User-Id": "10"})

    assert foreign_response.status_code == 404
    assert missing_response.status_code == 404


def test_delete_task_success(client):
    task_id = create_task(client).json()["id"]

    response = client.delete(f"/tasks/{task_id}", headers={"X-User-Id": "10"})
    list_response = client.get("/tasks", headers={"X-User-Id": "10"})

    assert response.status_code == 204
    assert list_response.json() == []


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
