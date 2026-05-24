import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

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


def test_connect_to_room_with_username(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        event = websocket.receive_json()

        assert event["type"] == "join"
        assert event["username"] == "alice"


def test_blank_username_closes_connection(client):
    with pytest.raises(WebSocketDisconnect) as exc:
        with client.websocket_connect("/ws/rooms/python?username=   "):
            pass

    assert exc.value.code == 1008


def test_send_message_and_receive_answer(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        websocket.receive_json()
        websocket.send_json({"type": "message", "text": "Всем привет"})
        event = websocket.receive_json()

        assert event == {
            "type": "message",
            "room_id": "python",
            "username": "alice",
            "text": "Всем привет",
        }


def test_two_clients_in_same_room_receive_message(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as alice:
        alice.receive_json()
        with client.websocket_connect("/ws/rooms/python?username=bob") as bob:
            alice.receive_json()
            bob.receive_json()

            alice.send_json({"type": "message", "text": "hello"})

            assert alice.receive_json()["text"] == "hello"
            assert bob.receive_json()["text"] == "hello"


def test_users_from_different_rooms_do_not_share_messages(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as alice:
        alice.receive_json()
        with client.websocket_connect("/ws/rooms/java?username=bob") as bob:
            bob.receive_json()

            alice.send_json({"type": "message", "text": "only python"})

            assert alice.receive_json()["room_id"] == "python"
            assert client.get("/rooms/java/users").json()["users"] == ["bob"]


def test_long_message_returns_error(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        websocket.receive_json()
        websocket.send_json({"type": "message", "text": "x" * 301})
        event = websocket.receive_json()

        assert event == {"type": "error", "detail": "Message is too long"}


def test_disconnected_user_is_removed_from_room(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        websocket.receive_json()
        assert client.get("/rooms/python/users").json()["users"] == ["alice"]

    assert client.get("/rooms/python/users").json()["users"] == []
