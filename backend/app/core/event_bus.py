"""In-process async event bus for device state changes."""

import asyncio
import logging
from dataclasses import dataclass, field
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class DeviceEvent:
    type: str  # "state_update", "online", "offline", "discovered"
    device_id: str
    data: dict[str, Any] = field(default_factory=dict)


class EventBus:
    def __init__(self):
        self._subscribers: dict[str, asyncio.Queue[DeviceEvent]] = {}

    def subscribe(self, subscriber_id: str) -> asyncio.Queue[DeviceEvent]:
        queue: asyncio.Queue[DeviceEvent] = asyncio.Queue(maxsize=100)
        self._subscribers[subscriber_id] = queue
        logger.debug("Subscriber added: %s", subscriber_id)
        return queue

    def unsubscribe(self, subscriber_id: str):
        self._subscribers.pop(subscriber_id, None)
        logger.debug("Subscriber removed: %s", subscriber_id)

    async def publish(self, event: DeviceEvent):
        for sub_id, queue in list(self._subscribers.items()):
            try:
                queue.put_nowait(event)
            except asyncio.QueueFull:
                logger.warning("Queue full for subscriber %s, dropping event", sub_id)


event_bus = EventBus()
