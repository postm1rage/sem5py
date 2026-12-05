import asyncio
import logging
import time

import httpx
from redis.asyncio import Redis

from app.storage import update_task


logger = logging.getLogger(__name__)


def send_email(email: str, message: str):
    time.sleep(2)
    logger.info("Email sent to %s: %s", email, message)


def sync_cpu_bound(data: dict):
    time.sleep(3)
    return {"computed": data.get("value", 0) * 2}


async def long_running_task(redis: Redis, task_id: str, name: str):
    total = 10
    for step in range(total + 1):
        if not await update_task(redis, task_id, "running", {"progress": step, "total": total}):
            return None
        if step < total:
            await asyncio.sleep(1)

    result = {"output": f"Processed {name}", "success": True}
    if await update_task(redis, task_id, "completed", result):
        return result


async def send_callback(client: httpx.AsyncClient, task_id: str, url: str, result: dict):
    for attempt in range(1, 4):
        try:
            response = await client.post(url, json=result)
            response.raise_for_status()
            return
        except (httpx.HTTPError, httpx.InvalidURL) as error:
            logger.warning("Task %s callback attempt %s failed: %s", task_id, attempt, error)
            if attempt < 3:
                await asyncio.sleep(1)


async def run_worker(queue: asyncio.Queue, redis: Redis):
    async with httpx.AsyncClient(timeout=5) as client:
        while True:
            task_id, name, callback_url = await queue.get()
            try:
                try:
                    result = await long_running_task(redis, task_id, name)
                except Exception as error:
                    logger.exception("Task %s failed", task_id)
                    result = {"error": str(error)}
                    await update_task(redis, task_id, "error", result)

                if callback_url and result is not None:
                    await send_callback(client, task_id, callback_url, result)
            except Exception:
                logger.exception("Could not finish task %s", task_id)
            finally:
                queue.task_done()
