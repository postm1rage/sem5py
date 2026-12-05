import asyncio
import logging
from contextlib import asynccontextmanager, suppress

from fastapi import FastAPI
from redis.asyncio import Redis

from app.config import settings
from app.routers import notifications_router, tasks_router, websocket_router
from app.tasks import run_worker


@asynccontextmanager
async def lifespan(app: FastAPI):
    logging.basicConfig(level=logging.INFO)
    async with Redis.from_url(settings.redis_url, decode_responses=True) as redis:
        await redis.ping()
        queue = asyncio.Queue()
        app.state.redis = redis
        app.state.queue = queue
        worker = asyncio.create_task(run_worker(queue, redis))
        try:
            yield
        finally:
            await queue.join()
            worker.cancel()
            with suppress(asyncio.CancelledError):
                await worker


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.include_router(notifications_router)
app.include_router(tasks_router)
app.include_router(websocket_router)


@app.get("/")
async def root():
    return {"message": "Hello, Async FastAPI!"}
