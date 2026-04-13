"""
WebSocket Router

Handles real-time WebSocket connections for live updates.
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from websocket_manager import manager as ws_manager

router = APIRouter()


@router.websocket("/ws/updates")  # WebSocket decorators don't support tags
async def websocket_updates(websocket: WebSocket):
    """WebSocket endpoint for real-time article updates"""
    await ws_manager.connect(websocket)
    try:
        while True:
            # Keep connection alive and handle incoming messages
            data = await websocket.receive_text()
            # Echo back or handle client messages if needed
            await websocket.send_text(f"Message received: {data}")
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)


@router.websocket("/ws/agent-status")  # WebSocket decorators don't support tags
async def websocket_agent_status(websocket: WebSocket):
    """WebSocket endpoint for real-time agent status updates"""
    await ws_manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # Handle agent status queries
            from agent_monitor import agent_monitor
            status = agent_monitor.get_all_statuses()
            await websocket.send_json({"agent_statuses": status})
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
