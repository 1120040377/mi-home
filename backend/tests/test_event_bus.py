"""Tests for the EventBus."""

import asyncio

import pytest

from app.core.event_bus import DeviceEvent, EventBus


@pytest.mark.asyncio
async def test_subscribe_and_publish():
    """After subscribing, the subscriber should receive published events."""
    bus = EventBus()
    queue = bus.subscribe("sub-1")

    event = DeviceEvent(type="state_update", device_id="dev-1", data={"key": "val"})
    await bus.publish(event)

    received = queue.get_nowait()
    assert received.type == "state_update"
    assert received.device_id == "dev-1"
    assert received.data == {"key": "val"}


@pytest.mark.asyncio
async def test_unsubscribe():
    """After unsubscribing, the subscriber should no longer receive events."""
    bus = EventBus()
    queue = bus.subscribe("sub-1")
    bus.unsubscribe("sub-1")

    await bus.publish(DeviceEvent(type="online", device_id="dev-1"))

    assert queue.empty()


@pytest.mark.asyncio
async def test_multiple_subscribers():
    """All subscribers should receive the same published event."""
    bus = EventBus()
    q1 = bus.subscribe("sub-1")
    q2 = bus.subscribe("sub-2")

    event = DeviceEvent(type="offline", device_id="dev-1")
    await bus.publish(event)

    assert q1.get_nowait() == event
    assert q2.get_nowait() == event


@pytest.mark.asyncio
async def test_full_queue_no_block():
    """When a subscriber's queue is full, publish should not block."""
    bus = EventBus()
    queue = bus.subscribe("sub-1")

    # Fill up the queue (maxsize=100)
    for i in range(100):
        await bus.publish(DeviceEvent(type="state_update", device_id=f"dev-{i}"))

    assert queue.full()

    # Publishing one more should NOT block; event is dropped silently.
    await asyncio.wait_for(
        bus.publish(DeviceEvent(type="state_update", device_id="overflow")),
        timeout=1.0,
    )

    # Queue size should still be 100 (the overflowing event was dropped).
    assert queue.qsize() == 100
