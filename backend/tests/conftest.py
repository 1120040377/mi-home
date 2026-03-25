"""Shared test fixtures for the Mi-Home backend test suite."""

import asyncio
import sys
from unittest.mock import AsyncMock, MagicMock

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine
from sqlmodel import SQLModel
from sqlmodel.ext.asyncio.session import AsyncSession

# ---------------------------------------------------------------------------
# Mock device_comm BEFORE any app code imports it.
# This prevents the real `miio` library from being imported at module level.
# ---------------------------------------------------------------------------
_device_comm_mock = MagicMock()


async def _mock_get_device_info(ip, token):
    return {
        "model": "test.device.v1",
        "firmware_version": "1.0",
        "hardware_version": "ESP8266",
        "mac": "AA:BB:CC:DD:EE:FF",
    }


async def _mock_get_properties(ip, token, props):
    return [
        {"siid": p["siid"], "piid": p["piid"], "value": True, "code": 0}
        for p in props
    ]


async def _mock_set_property(ip, token, siid, piid, value):
    return {"code": 0, "siid": siid, "piid": piid}


async def _mock_call_action(ip, token, siid, aiid, params=None):
    return {"code": 0}


async def _mock_check_alive(ip, token):
    return True


async def _mock_send_handshake(ip):
    return {"ip": ip, "device_id": "12345678"}


_device_comm_mock.get_device_info = _mock_get_device_info
_device_comm_mock.get_properties = _mock_get_properties
_device_comm_mock.set_property = _mock_set_property
_device_comm_mock.call_action = _mock_call_action
_device_comm_mock.check_alive = _mock_check_alive
_device_comm_mock.send_handshake = _mock_send_handshake

# Inject the mock into sys.modules so `from app.core import device_comm` uses it.
sys.modules["app.core.device_comm"] = _device_comm_mock
# Also block the real miio from loading accidentally.
sys.modules.setdefault("miio", MagicMock())
sys.modules.setdefault("miio.exceptions", MagicMock())

# Now it is safe to import app modules.
from app.core.device_manager import device_manager  # noqa: E402
from app.db.engine import get_session  # noqa: E402
from app.main import app  # noqa: E402


# ---------------------------------------------------------------------------
# Database fixtures
# ---------------------------------------------------------------------------
@pytest_asyncio.fixture()
async def test_db():
    """Create a fresh in-memory SQLite database for every test."""
    engine = create_async_engine("sqlite+aiosqlite://", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest_asyncio.fixture()
async def test_session(test_db):
    """Provide an AsyncSession bound to the in-memory database."""
    async with AsyncSession(test_db) as session:
        yield session


# ---------------------------------------------------------------------------
# HTTP client fixture
# ---------------------------------------------------------------------------
@pytest_asyncio.fixture()
async def test_client(test_db):
    """
    httpx.AsyncClient that talks to the FastAPI app with the test DB.

    We override the `get_session` dependency so every request uses the
    in-memory database instead of the real one.
    """

    # Clear the singleton device_manager between tests.
    device_manager._devices.clear()

    async def _override_get_session():
        async with AsyncSession(test_db) as session:
            yield session

    app.dependency_overrides[get_session] = _override_get_session

    transport = ASGITransport(app=app, raise_app_exceptions=False)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client

    app.dependency_overrides.clear()
    device_manager._devices.clear()


# ---------------------------------------------------------------------------
# Cloud client fixtures
# ---------------------------------------------------------------------------
MOCK_CLOUD_DEVICES = [
    {
        "did": "12345678",
        "name": "测试灯",
        "model": "yeelink.light.test",
        "ip": "192.168.1.100",
        "token": "a" * 32,
        "is_online": True,
    },
    {
        "did": "87654321",
        "name": "测试插座",
        "model": "cuco.plug.test",
        "ip": "192.168.1.101",
        "token": "b" * 32,
        "is_online": False,
    },
]


@pytest_asyncio.fixture()
async def mock_cloud_client(monkeypatch):
    """Mock the cloud_client singleton so no real network requests are made.

    After the test, the original state is restored automatically by monkeypatch.
    """
    from app.core.cloud_client import cloud_client

    # Store original state to allow per-test overrides
    _logged_in = True

    async def _mock_login(username: str, password: str, region: str = "cn"):
        nonlocal _logged_in
        _logged_in = True
        return True

    async def _mock_get_devices(region=None):
        return list(MOCK_CLOUD_DEVICES)

    async def _mock_logout():
        nonlocal _logged_in
        _logged_in = False
        cloud_client._cloud = None

    monkeypatch.setattr(cloud_client, "login", _mock_login)
    monkeypatch.setattr(cloud_client, "get_devices", _mock_get_devices)
    monkeypatch.setattr(cloud_client, "logout", _mock_logout)
    # Make is_logged_in return True by setting the internal _cloud to a truthy value
    cloud_client._cloud = True

    yield cloud_client

    # Cleanup: reset cloud_client state
    cloud_client._cloud = None
    cloud_client._devices_cache = []


# ---------------------------------------------------------------------------
# Spec manager fixtures
# ---------------------------------------------------------------------------
MOCK_SPEC_DATA = {
    "type": "urn:miot-spec-v2:device:light:yeelink",
    "description": "Test Light",
    "services": [
        {
            "iid": 2,
            "type": "urn:miot-spec-v2:service:light",
            "description": "Light",
            "properties": [
                {
                    "iid": 1,
                    "description": "Switch Status",
                    "format": "bool",
                    "access": ["read", "write", "notify"],
                },
                {
                    "iid": 2,
                    "description": "Brightness",
                    "format": "uint8",
                    "access": ["read", "write"],
                    "value_range": {"min": 1, "max": 100, "step": 1},
                    "unit": "percentage",
                },
            ],
            "actions": [],
        }
    ],
}


@pytest_asyncio.fixture()
async def mock_spec_manager(monkeypatch):
    """Mock the spec_manager singleton to return pre-defined spec data.

    - get_spec("yeelink.light.test") returns a valid DeviceSpec.
    - get_spec(<anything else>) returns None (triggers 404).
    """
    from app.core.spec_manager import spec_manager
    from app.models.miot import (
        DeviceSpec,
        MiotProperty,
        MiotService,
        MiotValueRange,
    )

    mock_spec = DeviceSpec(
        type=MOCK_SPEC_DATA["type"],
        description=MOCK_SPEC_DATA["description"],
        services=[
            MiotService(
                iid=svc["iid"],
                type=svc["type"],
                description=svc["description"],
                properties=[
                    MiotProperty(
                        iid=p["iid"],
                        description=p["description"],
                        format=p["format"],
                        access=p["access"],
                        value_range=MiotValueRange(**p["value_range"])
                        if "value_range" in p
                        else None,
                        unit=p.get("unit", ""),
                    )
                    for p in svc["properties"]
                ],
                actions=[],
            )
            for svc in MOCK_SPEC_DATA["services"]
        ],
    )

    async def _mock_get_spec(model, session=None):
        if model == "yeelink.light.test":
            return mock_spec
        return None

    monkeypatch.setattr(spec_manager, "get_spec", _mock_get_spec)

    yield spec_manager
