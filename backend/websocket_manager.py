from fastapi import WebSocket, WebSocketDisconnect
from typing import List
from datetime import datetime
import json

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        print(f"✅ New WebSocket connection. Total: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        print(f"❌ WebSocket disconnected. Total: {len(self.active_connections)}")

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: dict):
        """Broadcast message to all connected clients"""
        message_json = json.dumps(message)
        for connection in self.active_connections:
            try:
                await connection.send_text(message_json)
            except:
                # Remove dead connections
                self.disconnect(connection)
    
    async def notify_new_article(self, article_id: int, title: str, category: str):
        """Send new article notification to all clients"""
        await self.broadcast({
            "type": "new_article",
            "data": {
                "id": article_id,
                "title": title,
                "category": category,
                "timestamp": str(datetime.utcnow())
            }
        })

manager = ConnectionManager()
