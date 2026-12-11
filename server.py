"""CampusNova Web Demo host with cross-device live attendance sync.

Demo-only: in-memory attendance state resets when the server restarts.
Use HTTPS in deployment so browsers can establish a secure WebSocket.
"""
import asyncio
import json
import os
from pathlib import Path
from typing import Any

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

BASE_DIR = Path(__file__).resolve().parent
app = FastAPI(title="CampusNova Demonstration Server")
attendance_state: dict[str, Any] = {"sessions": []}
clients: set[WebSocket] = set()


async def broadcast_state() -> None:
    message = json.dumps(attendance_state)
    stale = []
    for socket in list(clients):
        try:
            await socket.send_text(message)
        except Exception:
            stale.append(socket)
    for socket in stale:
        clients.discard(socket)


@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "CampusNova demo", "live_attendance": True}


@app.get("/api/attendance")
async def get_attendance():
    return JSONResponse(attendance_state)


@app.put("/api/attendance")
async def replace_attendance(payload: dict[str, Any]):
    sessions = payload.get("sessions")
    if not isinstance(sessions, list):
        return JSONResponse({"error": "sessions must be a list"}, status_code=400)
    attendance_state["sessions"] = sessions
    await broadcast_state()
    return {"ok": True, "session_count": len(sessions)}


@app.websocket("/ws/attendance")
async def attendance_socket(socket: WebSocket):
    await socket.accept()
    clients.add(socket)
    await socket.send_text(json.dumps(attendance_state))
    try:
        while True:
            raw = await socket.receive_text()
            try:
                message = json.loads(raw)
            except json.JSONDecodeError:
                continue
            if message.get("type") == "replace" and isinstance(message.get("sessions"), list):
                attendance_state["sessions"] = message["sessions"]
                await broadcast_state()
    except WebSocketDisconnect:
        clients.discard(socket)
    except Exception:
        clients.discard(socket)


# Keep API/WebSocket routes above the static mount.
app.mount("/", StaticFiles(directory=str(BASE_DIR), html=True), name="web")
