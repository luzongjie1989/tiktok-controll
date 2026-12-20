import json
from typing import Any
from fastapi import WebSocket

from app.core.redis_client import queue_client


class ConnectionManager:
    """WebSocket 连接管理：向管理后台实时推送设备状态与任务执行进度。"""

    def __init__(self) -> None:
        self._connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self._connections.append(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        if websocket in self._connections:
            self._connections.remove(websocket)

    async def broadcast(self, event: str, data: dict[str, Any]) -> None:
        message = json.dumps({"event": event, "data": data}, ensure_ascii=False)
        stale: list[WebSocket] = []
        for ws in self._connections:
            try:
                await ws.send_text(message)
            except Exception:
                stale.append(ws)
        for ws in stale:
            self.disconnect(ws)


ws_manager = ConnectionManager()


def dispatch_task_to_queue(task_id: int, task_type: str, mode: str, serials: list[str], payload: dict[str, Any]) -> str:
    return queue_client.enqueue(
        {
            "task_id": task_id,
            "task_type": task_type,
            "mode": mode,
            "target_serials": serials,
            "payload": payload,
        }
    )
