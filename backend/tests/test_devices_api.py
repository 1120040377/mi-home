"""Tests for the /api/devices endpoints."""

import pytest


@pytest.mark.asyncio
async def test_list_devices_empty(test_client):
    """Initially the device list should be empty."""
    resp = await test_client.get("/api/devices")
    assert resp.status_code == 200
    assert resp.json() == []


@pytest.mark.asyncio
async def test_create_device(test_client):
    """POST /api/devices should create a device and return its fields."""
    payload = {"ip": "192.168.1.100", "token": "aabbccdd" * 4, "model": "yeelink.light.lamp1", "name": "Desk Lamp"}
    resp = await test_client.post("/api/devices", json=payload)
    assert resp.status_code == 200
    body = resp.json()
    assert body["ip"] == payload["ip"]
    assert body["token"] == payload["token"]
    assert body["model"] == payload["model"]
    assert body["name"] == payload["name"]
    assert "id" in body
    assert body["is_online"] is True  # mock check_alive returns True


@pytest.mark.asyncio
async def test_create_device_auto_detect_model(test_client):
    """When model is not provided, it should be auto-detected via device_comm."""
    payload = {"ip": "192.168.1.101", "token": "aabbccdd" * 4}
    resp = await test_client.post("/api/devices", json=payload)
    assert resp.status_code == 200
    body = resp.json()
    # mock get_device_info returns model "test.device.v1"
    assert body["model"] == "test.device.v1"


@pytest.mark.asyncio
async def test_get_device(test_client):
    """GET /api/devices/{id} should return the created device."""
    payload = {"ip": "192.168.1.102", "token": "aabbccdd" * 4, "model": "test.model"}
    create_resp = await test_client.post("/api/devices", json=payload)
    device_id = create_resp.json()["id"]

    resp = await test_client.get(f"/api/devices/{device_id}")
    assert resp.status_code == 200
    assert resp.json()["id"] == device_id
    assert resp.json()["model"] == "test.model"


@pytest.mark.asyncio
async def test_get_device_not_found(test_client):
    """GET /api/devices/{id} with a non-existent ID should return 404."""
    resp = await test_client.get("/api/devices/nonexistent")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_update_device_name(test_client):
    """PATCH /api/devices/{id} should update the device name."""
    payload = {"ip": "192.168.1.103", "token": "aabbccdd" * 4, "model": "test.model"}
    create_resp = await test_client.post("/api/devices", json=payload)
    device_id = create_resp.json()["id"]

    resp = await test_client.patch(f"/api/devices/{device_id}", json={"name": "New Name"})
    assert resp.status_code == 200
    assert resp.json()["name"] == "New Name"


@pytest.mark.asyncio
async def test_delete_device(test_client):
    """DELETE /api/devices/{id} should remove the device; list should be empty after."""
    payload = {"ip": "192.168.1.104", "token": "aabbccdd" * 4, "model": "test.model"}
    create_resp = await test_client.post("/api/devices", json=payload)
    device_id = create_resp.json()["id"]

    resp = await test_client.delete(f"/api/devices/{device_id}")
    assert resp.status_code == 200
    assert resp.json()["ok"] is True

    list_resp = await test_client.get("/api/devices")
    assert list_resp.json() == []


@pytest.mark.asyncio
async def test_delete_device_not_found(test_client):
    """DELETE /api/devices/{id} with a non-existent ID should return 404."""
    resp = await test_client.delete("/api/devices/nonexistent")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_get_device_status(test_client):
    """GET /api/devices/{id}/status should return a CommandResult."""
    payload = {"ip": "192.168.1.105", "token": "aabbccdd" * 4, "model": "test.model"}
    create_resp = await test_client.post("/api/devices", json=payload)
    device_id = create_resp.json()["id"]

    resp = await test_client.get(f"/api/devices/{device_id}/status")
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert "data" in body


@pytest.mark.asyncio
async def test_set_device_property(test_client):
    """POST /api/devices/{id}/properties should return a CommandResult."""
    payload = {"ip": "192.168.1.106", "token": "aabbccdd" * 4, "model": "test.model"}
    create_resp = await test_client.post("/api/devices", json=payload)
    device_id = create_resp.json()["id"]

    resp = await test_client.post(
        f"/api/devices/{device_id}/properties",
        json={"siid": 2, "piid": 1, "value": True},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert body["data"]["code"] == 0


@pytest.mark.asyncio
async def test_call_device_action(test_client):
    """POST /api/devices/{id}/action should return a CommandResult."""
    payload = {"ip": "192.168.1.107", "token": "aabbccdd" * 4, "model": "test.model"}
    create_resp = await test_client.post("/api/devices", json=payload)
    device_id = create_resp.json()["id"]

    resp = await test_client.post(
        f"/api/devices/{device_id}/action",
        json={"siid": 2, "aiid": 1, "params": []},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert body["data"]["code"] == 0
