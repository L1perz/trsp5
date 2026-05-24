import os

from fastapi import FastAPI, WebSocket, WebSocketDisconnect

from app.routers import admin, tasks, users
from app.schemas import HealthResponse, RoomUsers
from app.websocket_manager import room_manager


app = FastAPI(title="KR5 FastAPI")

app.include_router(tasks.router)
app.include_router(users.router)
app.include_router(admin.router)


@app.get("/health", response_model=HealthResponse, tags=["health"])
def health() -> HealthResponse:
    return HealthResponse(status="ok", env=os.getenv("APP_ENV", "local"))


@app.get("/rooms/{room_id}/users", response_model=RoomUsers, tags=["rooms"])
def get_room_users(room_id: str) -> RoomUsers:
    return RoomUsers(room_id=room_id, users=room_manager.get_users(room_id))


@app.websocket("/ws/rooms/{room_id}")
async def room_websocket(websocket: WebSocket, room_id: str, username: str | None = None) -> None:
    if username is None or not username.strip():
        await websocket.close(code=1008)
        return

    clean_username = username.strip()
    await room_manager.connect(room_id, clean_username, websocket)

    try:
        while True:
            data = await websocket.receive_json()
            text = data.get("text", "")

            if len(text) > 300:
                await websocket.send_json({"type": "error", "detail": "Message is too long"})
                continue

            if data.get("type") == "message":
                await room_manager.broadcast(
                    room_id,
                    {
                        "type": "message",
                        "room_id": room_id,
                        "username": clean_username,
                        "text": text,
                    },
                )
    except WebSocketDisconnect:
        room_manager.disconnect(room_id, clean_username, websocket)
