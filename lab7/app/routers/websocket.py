import asyncio
import logging

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.storage import get_task


router = APIRouter(tags=["websocket"])
logger = logging.getLogger(__name__)


@router.websocket("/ws/task/{task_id}")
async def websocket_task_status(websocket: WebSocket, task_id: str):
    await websocket.accept()
    logger.info("WebSocket connected for task %s", task_id)
    previous = None
    try:
        while True:
            task = await get_task(websocket.app.state.redis, task_id)
            if task is None:
                await websocket.send_json({"error": "Task not found"})
                break
            if task != previous:
                await websocket.send_json(task)
                previous = task
            if task["status"] in ("completed", "error"):
                break
            try:
                message = await asyncio.wait_for(websocket.receive(), timeout=1)
            except TimeoutError:
                continue
            if message["type"] == "websocket.disconnect":
                return

        await websocket.close()
    except WebSocketDisconnect:
        pass
    finally:
        logger.info("WebSocket disconnected for task %s", task_id)
