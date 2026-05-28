from starlette.websockets import WebSocketDisconnect


def test_connect_valid_username_and_room_users(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        join = ws.receive_json()
        assert join["type"] == "join"
        r = client.get("/rooms/python/users")
        assert r.json() == {"room_id": "python", "users": ["alice"]}


def test_send_message_and_receive(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()
        ws.send_json({"type": "message", "text": "Всем привет"})
        data = ws.receive_json()
        assert data == {"type": "message", "room_id": "python", "username": "alice", "text": "Всем привет"}


def test_two_clients_same_room_receive_same_message(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as alice:
        alice.receive_json()
        with client.websocket_connect("/ws/rooms/python?username=bob") as bob:
            alice.receive_json()  # bob joined
            bob.receive_json()    # bob joined
            bob.send_json({"type": "message", "text": "hello"})
            data1 = alice.receive_json()
            data2 = bob.receive_json()
            assert data1 == data2
            assert data1["text"] == "hello"


def test_different_rooms_do_not_receive_foreign_messages(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as alice:
        alice.receive_json()
        with client.websocket_connect("/ws/rooms/java?username=bob") as bob:
            bob.receive_json()
            bob.send_json({"type": "message", "text": "java only"})
            assert bob.receive_json()["room_id"] == "java"
            alice.send_json({"type": "message", "text": "python only"})
            assert alice.receive_json()["room_id"] == "python"


def test_long_message_returns_error(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()
        ws.send_json({"type": "message", "text": "x" * 301})
        data = ws.receive_json()
        assert data == {"type": "error", "detail": "Message is too long"}


def test_disconnect_removes_user(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()
        assert "alice" in client.get("/rooms/python/users").json()["users"]
    assert "alice" not in client.get("/rooms/python/users").json()["users"]


def test_empty_username_closes_with_1008(client):
    try:
        with client.websocket_connect("/ws/rooms/python?username=%20%20"):
            pass
    except WebSocketDisconnect as exc:
        assert exc.code == 1008
