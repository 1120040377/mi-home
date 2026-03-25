from fastapi import APIRouter

from app.api import cloud, devices, discovery, specs, ws

api_router = APIRouter()
api_router.include_router(devices.router)
api_router.include_router(discovery.router)
api_router.include_router(cloud.router)
api_router.include_router(specs.router)
api_router.include_router(ws.router)
