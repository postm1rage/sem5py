import json
import logging
from uuid import uuid4

from redis.asyncio import Redis


TASK_TTL = 3600
logger = logging.getLogger(__name__)


async def create_task(redis: Redis):
    task_id = str(uuid4())
    task = {"status": "pending", "result": None}
    await redis.set(f"task:{task_id}", json.dumps(task), ex=TASK_TTL)
    logger.info("Task %s created (pending)", task_id)
    return task_id


async def update_task(redis: Redis, task_id: str, status: str, result=None):
    task = {"status": status, "result": result}
    updated = await redis.set(
        f"task:{task_id}", json.dumps(task), ex=TASK_TTL, xx=True
    )
    if updated:
        logger.info("Task %s: %s", task_id, status)
    return updated


async def get_task(redis: Redis, task_id: str):
    task = await redis.get(f"task:{task_id}")
    if task is not None:
        return json.loads(task)
