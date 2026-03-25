import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.config import settings
from app.core.device_manager import device_manager
from app.db.engine import get_session, init_db

logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


async def poll_loop():
    """Background task that polls all devices periodically."""
    while True:
        try:
            async for session in get_session():
                await device_manager.poll_all(session)
        except Exception as e:
            logger.error("Poll loop error: %s", e)
        await asyncio.sleep(settings.poll_interval_seconds)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Initializing database...")
    await init_db()

    logger.info("Loading devices from database...")
    async for session in get_session():
        await device_manager.load_from_db(session)

    logger.info("Starting poll loop (interval: %ds)...", settings.poll_interval_seconds)
    poll_task = asyncio.create_task(poll_loop())

    logger.info("Mi-Home backend ready!")

    yield

    # Shutdown
    poll_task.cancel()
    try:
        await poll_task
    except asyncio.CancelledError:
        pass
    logger.info("Mi-Home backend shutdown.")


app = FastAPI(
    title="Mi-Home",
    description="小米智能设备私有局域网控制平台",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


@app.get("/api/health")
async def health():
    return {
        "status": "ok",
        "devices_count": len(device_manager.devices),
    }
