from datetime import datetime

from sqlmodel import Field, SQLModel


class Device(SQLModel, table=True):
    __tablename__ = "devices"

    id: str = Field(primary_key=True)
    name: str = Field(default="")
    ip: str
    token: str
    model: str = Field(default="")
    device_type: str = Field(default="unknown")
    is_online: bool = Field(default=False)
    last_seen: datetime | None = Field(default=None)
    last_state_json: str = Field(default="{}")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)


class MiotSpecCache(SQLModel, table=True):
    __tablename__ = "miot_spec_cache"

    model: str = Field(primary_key=True)
    urn: str = Field(default="")
    spec_json: str = Field(default="{}")
    fetched_at: datetime = Field(default_factory=datetime.now)
    expires_at: datetime = Field(default_factory=datetime.now)
