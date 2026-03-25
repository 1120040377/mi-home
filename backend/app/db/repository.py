from datetime import datetime

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.db import Device, MiotSpecCache


class DeviceRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list_all(self) -> list[Device]:
        result = await self.session.exec(select(Device))
        return list(result.all())

    async def get_by_id(self, device_id: str) -> Device | None:
        return await self.session.get(Device, device_id)

    async def create(self, device: Device) -> Device:
        self.session.add(device)
        await self.session.commit()
        await self.session.refresh(device)
        return device

    async def update(self, device: Device) -> Device:
        device.updated_at = datetime.now()
        self.session.add(device)
        await self.session.commit()
        await self.session.refresh(device)
        return device

    async def delete(self, device_id: str) -> bool:
        device = await self.get_by_id(device_id)
        if not device:
            return False
        await self.session.delete(device)
        await self.session.commit()
        return True


class SpecRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_model(self, model: str) -> MiotSpecCache | None:
        return await self.session.get(MiotSpecCache, model)

    async def save(self, spec: MiotSpecCache) -> MiotSpecCache:
        self.session.add(spec)
        await self.session.commit()
        await self.session.refresh(spec)
        return spec

    async def is_fresh(self, model: str) -> bool:
        spec = await self.get_by_model(model)
        if not spec:
            return False
        return spec.expires_at > datetime.now()
