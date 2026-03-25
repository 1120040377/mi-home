import asyncio
import json
import logging
import uuid

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.core.event_bus import event_bus

router = APIRouter()
logger = logging.getLogger(__name__)


@router.websocket("/ws/devices")
async def device_websocket(websocket: WebSocket):
    await websocket.accept()
    subscriber_id = str(uuid.uuid4())[:8]
    queue = event_bus.subscribe(subscriber_id)

    logger.info("WebSocket client connected: %s", subscriber_id)

    try:
        while True:
            try:
                event = await asyncio.wait_for(queue.get(), timeout=30.0)
                await websocket.send_json(
                    {
                        "type": event.type,
                        "device_id": event.device_id,
                        "data": event.data,
                    }
                )
            except asyncio.TimeoutError:
                # Send ping to keep alive
                await websocket.send_json({"type": "ping"})
    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected: %s", subscriber_id)
    except Exception as e:
        logger.error("WebSocket error for %s: %s", subscriber_id, e)
    finally:
        event_bus.unsubscribe(subscriber_id)
