from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.services.task_dispatcher import ws_manager

router = APIRouter(tags=["WebSocket 实时状态"])


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await ws_manager.connect(websocket)
    try:
        while True:
            msg = await websocket.receive_text()
            if msg == "ping":
                await websocket.send_text('{"event":"pong"}')
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
