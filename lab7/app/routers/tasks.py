import asyncio

from fastapi import APIRouter, BackgroundTasks, HTTPException, Request
from pydantic import BaseModel, HttpUrl

from app.storage import create_task, get_task
from app.tasks import send_email, sync_cpu_bound


router = APIRouter(prefix="/tasks", tags=["tasks"])
notifications_router = APIRouter(prefix="/notify", tags=["notifications"])


class TaskInput(BaseModel):
    name: str = "unknown"
    callback_url: HttpUrl | None = None


@notifications_router.post("/email")
async def notify_email(email: str, message: str, background_tasks: BackgroundTasks):
    background_tasks.add_task(send_email, email, message)
    return {"status": "email will be sent in background"}


@router.post("/process")
async def start_processing(data: TaskInput, request: Request):
    task_id = await create_task(request.app.state.redis)
    callback_url = str(data.callback_url) if data.callback_url else None
    request.app.state.queue.put_nowait((task_id, data.name, callback_url))
    return {"task_id": task_id}


@router.post("/compute")
async def compute_sync(data: dict):
    return await asyncio.to_thread(sync_cpu_bound, data)


@router.get("/{task_id}")
async def get_task_status(task_id: str, request: Request):
    task = await get_task(request.app.state.redis, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task
