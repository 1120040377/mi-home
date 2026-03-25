"""Central device lifecycle manager."""

import asyncio
import json
import logging
import uuid
from datetime import datetime

from sqlmodel.ext.asyncio.session import AsyncSession

from app.core import device_comm
from app.core.event_bus import DeviceEvent, event_bus
from app.db.repository import DeviceRepository
from app.models.db import Device

logger = logging.getLogger(__name__)


class ManagedDevice:
    """In-memory representation of a managed device."""

    def __init__(self, device: Device):
        self.id = device.id
        self.name = device.name
        self.ip = device.ip
        self.token = device.token
        self.model = device.model
        self.device_type = device.device_type
        self.is_online = device.is_online
        self.last_state: dict = json.loads(device.last_state_json or "{}")


class DeviceManager:
    def __init__(self):
        self._devices: dict[str, ManagedDevice] = {}
        self._poll_task: asyncio.Task | None = None

    @property
    def devices(self) -> dict[str, ManagedDevice]:
        return self._devices

    async def load_from_db(self, session: AsyncSession):
        repo = DeviceRepository(session)
        db_devices = await repo.list_all()
        for d in db_devices:
            self._devices[d.id] = ManagedDevice(d)
        logger.info("Loaded %d devices from database", len(db_devices))

    async def add_device(
        self, session: AsyncSession, ip: str, token: str, model: str = "", name: str = ""
    ) -> ManagedDevice:
        device_id = str(uuid.uuid4())[:8]

        # Try to get device info if model not provided
        if not model:
            try:
                info = await device_comm.get_device_info(ip, token)
                model = info.get("model", "")
            except Exception as e:
                logger.warning("Could not get device info for %s: %s", ip, e)

        db_device = Device(
            id=device_id,
            name=name or model or f"device-{device_id}",
            ip=ip,
            token=token,
            model=model,
            is_online=False,
        )

        repo = DeviceRepository(session)
        await repo.create(db_device)

        managed = ManagedDevice(db_device)
        self._devices[device_id] = managed

        # Check if alive
        alive = await device_comm.check_alive(ip, token)
        if alive:
            managed.is_online = True
            db_device.is_online = True
            db_device.last_seen = datetime.now()
            await repo.update(db_device)

        logger.info("Added device %s (%s) at %s", device_id, model, ip)
        return managed

    async def remove_device(self, session: AsyncSession, device_id: str) -> bool:
        repo = DeviceRepository(session)
        deleted = await repo.delete(device_id)
        if deleted:
            self._devices.pop(device_id, None)
            logger.info("Removed device %s", device_id)
        return deleted

    async def get_status(self, device_id: str, props: list[dict] | None = None) -> dict:
        managed = self._devices.get(device_id)
        if not managed:
            raise ValueError(f"Device {device_id} not found")

        if not props:
            return managed.last_state

        try:
            result = await device_comm.get_properties(managed.ip, managed.token, props)
            # Update cached state
            for item in result:
                key = f"{item.get('siid', 0)}-{item.get('piid', 0)}"
                managed.last_state[key] = item.get("value")
            managed.is_online = True
            return result
        except Exception as e:
            logger.error("Failed to get status for %s: %s", device_id, e)
            managed.is_online = False
            raise

    async def set_property(
        self, device_id: str, siid: int, piid: int, value
    ) -> dict:
        managed = self._devices.get(device_id)
        if not managed:
            raise ValueError(f"Device {device_id} not found")

        result = await device_comm.set_property(
            managed.ip, managed.token, siid, piid, value
        )

        # Update cached state
        key = f"{siid}-{piid}"
        managed.last_state[key] = value

        # Publish event
        await event_bus.publish(
            DeviceEvent(
                type="state_update",
                device_id=device_id,
                data={"siid": siid, "piid": piid, "value": value},
            )
        )

        return result

    async def call_action(
        self, device_id: str, siid: int, aiid: int, params: list | None = None
    ) -> dict:
        managed = self._devices.get(device_id)
        if not managed:
            raise ValueError(f"Device {device_id} not found")

        return await device_comm.call_action(
            managed.ip, managed.token, siid, aiid, params
        )

    async def poll_all(self, session: AsyncSession):
        """Poll all devices for status updates."""
        repo = DeviceRepository(session)
        for device_id, managed in list(self._devices.items()):
            try:
                alive = await device_comm.check_alive(managed.ip, managed.token)
                was_online = managed.is_online
                managed.is_online = alive

                if alive and not was_online:
                    await event_bus.publish(
                        DeviceEvent(type="online", device_id=device_id)
                    )
                elif not alive and was_online:
                    await event_bus.publish(
                        DeviceEvent(type="offline", device_id=device_id)
                    )

                # Update DB
                db_device = await repo.get_by_id(device_id)
                if db_device:
                    db_device.is_online = alive
                    if alive:
                        db_device.last_seen = datetime.now()
                        db_device.last_state_json = json.dumps(managed.last_state)
                    await repo.update(db_device)

            except Exception as e:
                logger.error("Poll error for %s: %s", device_id, e)


# Singleton
device_manager = DeviceManager()
