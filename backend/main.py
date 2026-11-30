"""Local FastAPI dashboard and chat API for the Antigravity SDK prototype."""

from __future__ import annotations

import asyncio
import json
import logging
import os
from contextlib import asynccontextmanager
from ipaddress import ip_address
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.requests import HTTPConnection

from agent_manager import AgentManager

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")
PORT = int(os.getenv("PORT", "8765"))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s  %(message)s",
)
logger = logging.getLogger(__name__)

active_connections: set[WebSocket] = set()
agent_manager = AgentManager()


def is_local_request(connection: HTTPConnection) -> bool:
    try:
        if connection.client is None or not ip_address(connection.client.host).is_loopback:
            return False
    except ValueError:
        return False

    origin = connection.headers.get("origin")
    return origin is None or origin == f"http://{connection.headers.get('host')}"


async def broadcast(event: dict[str, Any]) -> None:
    for ws in tuple(active_connections):
        try:
            await asyncio.wait_for(ws.send_json(event), timeout=2)
        except (asyncio.TimeoutError, RuntimeError, OSError, WebSocketDisconnect):
            active_connections.discard(ws)


agent_manager.set_broadcast(broadcast)


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.reply_task = None
    try:
        await agent_manager.start_agent()
    except Exception:
        logger.warning("SDK agent is unavailable. Check backend/.env and the SDK authentication setup.")
    try:
        yield
    finally:
        task = app.state.reply_task
        if task is not None:
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)
        await agent_manager.stop_agent()


app = FastAPI(title="Antigravity SDK Prototype", version="1.0.0", lifespan=lifespan)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1"])


@app.middleware("http")
async def require_local_http(request: Request, call_next):
    if not is_local_request(request):
        return JSONResponse({"message": "The SDK prototype is available on this laptop only."}, status_code=403)
    return await call_next(request)


async def stream_reply(content: str) -> None:
    try:
        await agent_manager.send_message(content)
    except Exception:
        logger.exception("SDK prompt failed")
        await broadcast({"type": "error", "message": "The SDK prompt failed. Check the server log."})


@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    if not is_local_request(ws):
        await ws.close(code=1008)
        return

    await ws.accept()
    try:
        await ws.send_json({"type": "connected", "message": "Connected to the local SDK prototype"})
        await ws.send_json({
            "type": "status",
            "agent_active": agent_manager.is_active,
            "status_message": agent_manager.status_message,
        })
        active_connections.add(ws)

        while True:
            raw = await ws.receive_text()
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                data = None
            if not isinstance(data, dict):
                await ws.send_json({"type": "error", "message": "Send a JSON object."})
                continue

            msg_type = data.get("type")
            if msg_type == "ping":
                await ws.send_json({"type": "pong"})
                continue
            if msg_type not in ("message", "chat"):
                await ws.send_json({"type": "error", "message": "Unknown message type."})
                continue

            content = data.get("content")
            if not isinstance(content, str) or not content.strip():
                await ws.send_json({"type": "error", "message": "Enter a text prompt."})
                continue
            if not agent_manager.is_active:
                await ws.send_json({"type": "error", "message": agent_manager.status_message})
                continue

            task = ws.app.state.reply_task
            if task is not None and not task.done():
                await ws.send_json({"type": "error", "message": "Wait for the current reply before sending another prompt."})
                continue
            ws.app.state.reply_task = asyncio.create_task(stream_reply(content.strip()))
    except WebSocketDisconnect:
        pass
    finally:
        active_connections.discard(ws)


@app.get("/api/status")
async def get_status():
    return {
        "agent_active": agent_manager.is_active,
        "status_message": agent_manager.status_message,
        "connections": len(active_connections),
    }


@app.get("/api/history")
async def get_history():
    return {"history": agent_manager.history}


@app.post("/api/agent/start")
async def start_agent():
    try:
        await agent_manager.start_agent()
    except Exception:
        return JSONResponse({"status": "error", "message": agent_manager.status_message}, status_code=503)
    await broadcast({"type": "status", "agent_active": agent_manager.is_active})
    return {"status": "Agent started"}


@app.post("/api/agent/stop")
async def stop_agent():
    task = app.state.reply_task
    if task is not None and not task.done():
        return JSONResponse({"status": "error", "message": "Wait for the current reply before stopping."}, status_code=409)
    await agent_manager.stop_agent()
    await broadcast({"type": "status", "agent_active": agent_manager.is_active})
    return {"status": "Agent stopped"}


app.mount("/", StaticFiles(directory=BASE_DIR / "static", html=True), name="static")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=PORT, proxy_headers=False)
