from collections import defaultdict
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

router = APIRouter(tags=["websocket"])

class RoomManager:
    def __init__(self):
        self.rooms: dict[str, dict[WebSocket, str]] = defaultdict(dict)

    async def connect(self, room_id: str, username: str, websocket: WebSocket):
        await websocket.accept()
        self.rooms[room_id][websocket] = username
        await self.broadcast(room_id, {"type": "join", "room_id": room_id, "username": username})

    def disconnect(self, room_id: str, username: str, websocket: WebSocket):
        if room_id in self.rooms:
            self.rooms[room_id].pop(websocket, None)
            if not self.rooms[room_id]:
                self.rooms.pop(room_id, None)

    async def broadcast(self, room_id: str, payload: dict):
        for ws in list(self.rooms.get(room_id, {}).keys()):
            await ws.send_json(payload)

    def get_users(self, room_id: str) -> list[str]:
        return list(self.rooms.get(room_id, {}).values())

manager = RoomManager()

@router.websocket("/ws/rooms/{room_id}")
async def room_ws(websocket: WebSocket, room_id: str, username: str | None = None):
    if username is None or not username.strip():
        await websocket.close(code=1008)
        return
    username = username.strip()
    await manager.connect(room_id, username, websocket)
    try:
        while True:
            data = await websocket.receive_json()
            if data.get("type") == "message":
                text = str(data.get("text", ""))
                if len(text) > 300:
                    await websocket.send_json({"type": "error", "detail": "Message is too long"})
                    continue
                await manager.broadcast(room_id, {
                    "type": "message",
                    "room_id": room_id,
                    "username": username,
                    "text": text,
                })
    except WebSocketDisconnect:
        manager.disconnect(room_id, username, websocket)

@router.get("/rooms/{room_id}/users")
def get_room_users(room_id: str):
    return {"room_id": room_id, "users": manager.get_users(room_id)}
