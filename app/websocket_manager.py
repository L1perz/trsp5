from fastapi import WebSocket


class RoomManager:
    def __init__(self) -> None:
        self.rooms: dict[str, list[tuple[str, WebSocket]]] = {}

    async def connect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self.rooms.setdefault(room_id, []).append((username, websocket))
        await self.broadcast(room_id, {"type": "join", "room_id": room_id, "username": username})

    def disconnect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        connections = self.rooms.get(room_id, [])
        self.rooms[room_id] = [
            item
            for item in connections
            if not (item[0] == username and item[1] is websocket)
        ]
        if not self.rooms[room_id]:
            self.rooms.pop(room_id)

    async def broadcast(self, room_id: str, payload: dict) -> None:
        for _username, websocket in list(self.rooms.get(room_id, [])):
            await websocket.send_json(payload)

    def get_users(self, room_id: str) -> list[str]:
        return [username for username, _websocket in self.rooms.get(room_id, [])]

    def clear(self) -> None:
        self.rooms.clear()


room_manager = RoomManager()
