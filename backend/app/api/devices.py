from fastapi import APIRouter, Depends, HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.device_manager import device_manager
from app.db.engine import get_session
from app.models.schemas import (
    ActionCall,
    CommandResult,
    DeviceCreate,
    DeviceResponse,
    DeviceUpdate,
    PropertySet,
)

router = APIRouter(prefix="/api/devices", tags=["devices"])


@router.get("", response_model=list[DeviceResponse])
async def list_devices(session: AsyncSession = Depends(get_session)):
    from app.db.repository import DeviceRepository

    repo = DeviceRepository(session)
    devices = await repo.list_all()

    # Sync online status from memory
    for d in devices:
        managed = device_manager.devices.get(d.id)
        if managed:
            d.is_online = managed.is_online

    return devices


@router.get("/{device_id}", response_model=DeviceResponse)
async def get_device(device_id: str, session: AsyncSession = Depends(get_session)):
    from app.db.repository import DeviceRepository

    repo = DeviceRepository(session)
    device = await repo.get_by_id(device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    managed = device_manager.devices.get(device_id)
    if managed:
        device.is_online = managed.is_online

    return device


@router.post("", response_model=DeviceResponse)
async def create_device(
    body: DeviceCreate, session: AsyncSession = Depends(get_session)
):
    managed = await device_manager.add_device(
        session, ip=body.ip, token=body.token, model=body.model, name=body.name
    )

    from app.db.repository import DeviceRepository

    repo = DeviceRepository(session)
    device = await repo.get_by_id(managed.id)
    return device


@router.patch("/{device_id}", response_model=DeviceResponse)
async def update_device(
    device_id: str,
    body: DeviceUpdate,
    session: AsyncSession = Depends(get_session),
):
    from app.db.repository import DeviceRepository

    repo = DeviceRepository(session)
    device = await repo.get_by_id(device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    if body.name is not None:
        device.name = body.name
    if body.ip is not None:
        device.ip = body.ip
    if body.token is not None:
        device.token = body.token

    await repo.update(device)

    # Update in-memory
    managed = device_manager.devices.get(device_id)
    if managed:
        if body.name is not None:
            managed.name = body.name
        if body.ip is not None:
            managed.ip = body.ip
        if body.token is not None:
            managed.token = body.token

    return device


@router.delete("/{device_id}")
async def delete_device(device_id: str, session: AsyncSession = Depends(get_session)):
    deleted = await device_manager.remove_device(session, device_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Device not found")
    return {"ok": True}


@router.get("/{device_id}/status", response_model=CommandResult)
async def get_device_status(device_id: str):
    if device_id not in device_manager.devices:
        raise HTTPException(status_code=404, detail="Device not found")

    try:
        managed = device_manager.devices[device_id]
        state = managed.last_state
        return CommandResult(success=True, data=state)
    except Exception as e:
        return CommandResult(success=False, error=str(e))


@router.post("/{device_id}/properties", response_model=CommandResult)
async def set_device_property(device_id: str, body: PropertySet):
    if device_id not in device_manager.devices:
        raise HTTPException(status_code=404, detail="Device not found")

    try:
        result = await device_manager.set_property(
            device_id, body.siid, body.piid, body.value
        )
        return CommandResult(success=True, data=result)
    except Exception as e:
        return CommandResult(success=False, error=str(e))


@router.post("/{device_id}/action", response_model=CommandResult)
async def call_device_action(device_id: str, body: ActionCall):
    if device_id not in device_manager.devices:
        raise HTTPException(status_code=404, detail="Device not found")

    try:
        result = await device_manager.call_action(
            device_id, body.siid, body.aiid, body.params
        )
        return CommandResult(success=True, data=result)
    except Exception as e:
        return CommandResult(success=False, error=str(e))
