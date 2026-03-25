from datetime import datetime

from pydantic import BaseModel


class DeviceCreate(BaseModel):
    ip: str
    token: str
    model: str = ""
    name: str = ""


class DeviceUpdate(BaseModel):
    name: str | None = None
    ip: str | None = None
    token: str | None = None


class DeviceResponse(BaseModel):
    id: str
    name: str
    ip: str
    token: str
    model: str
    device_type: str
    is_online: bool
    last_seen: datetime | None
    last_state_json: str
    created_at: datetime
    updated_at: datetime


class PropertySet(BaseModel):
    siid: int
    piid: int
    value: int | float | str | bool


class ActionCall(BaseModel):
    siid: int
    aiid: int
    params: list | None = None


class CloudLogin(BaseModel):
    username: str
    password: str
    region: str = "cn"


class CloudImport(BaseModel):
    device_ids: list[str]


class CommandResult(BaseModel):
    success: bool
    data: dict | list | None = None
    error: str | None = None
