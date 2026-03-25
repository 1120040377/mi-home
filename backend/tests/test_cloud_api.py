"""Tests for the /api/cloud endpoints."""

import pytest


# ---- POST /api/cloud/login ----


@pytest.mark.asyncio
async def test_cloud_login_success(test_client, mock_cloud_client):
    """POST /api/cloud/login with valid credentials should return success."""
    resp = await test_client.post(
        "/api/cloud/login",
        json={"username": "user@example.com", "password": "secret", "region": "cn"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert body["data"]["message"] == "Login successful"


@pytest.mark.asyncio
async def test_cloud_login_missing_params(test_client, mock_cloud_client):
    """POST /api/cloud/login without required fields should return 422."""
    # Missing both username and password
    resp = await test_client.post("/api/cloud/login", json={})
    assert resp.status_code == 422

    # Missing password
    resp = await test_client.post(
        "/api/cloud/login", json={"username": "user@example.com"}
    )
    assert resp.status_code == 422

    # Missing username
    resp = await test_client.post(
        "/api/cloud/login", json={"password": "secret"}
    )
    assert resp.status_code == 422


# ---- GET /api/cloud/devices ----


@pytest.mark.asyncio
async def test_cloud_get_devices(test_client, mock_cloud_client):
    """GET /api/cloud/devices should return the mock device list when logged in."""
    resp = await test_client.get("/api/cloud/devices")
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    devices = body["data"]["devices"]
    assert len(devices) == 2
    assert devices[0]["did"] == "12345678"
    assert devices[0]["name"] == "测试灯"
    assert devices[1]["did"] == "87654321"
    assert devices[1]["model"] == "cuco.plug.test"


@pytest.mark.asyncio
async def test_cloud_get_devices_not_logged_in(test_client):
    """GET /api/cloud/devices when not logged in should return an error."""
    from app.core.cloud_client import cloud_client

    # Ensure cloud_client is NOT logged in
    cloud_client._cloud = None

    resp = await test_client.get("/api/cloud/devices")
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is False
    assert "Not logged in" in body["error"]

    # Cleanup
    cloud_client._cloud = None


# ---- POST /api/cloud/import ----


@pytest.mark.asyncio
async def test_cloud_import_devices(test_client, mock_cloud_client):
    """POST /api/cloud/import should import selected devices to local DB."""
    resp = await test_client.post(
        "/api/cloud/import",
        json={"device_ids": ["12345678"]},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert body["data"]["imported"] == 1
    assert body["data"]["total_requested"] == 1

    # Verify the device now appears in /api/devices
    list_resp = await test_client.get("/api/devices")
    assert list_resp.status_code == 200
    devices = list_resp.json()
    assert len(devices) == 1
    assert devices[0]["ip"] == "192.168.1.100"


@pytest.mark.asyncio
async def test_cloud_import_nonexistent_device(test_client, mock_cloud_client):
    """POST /api/cloud/import with a non-existent did should import 0 devices."""
    resp = await test_client.post(
        "/api/cloud/import",
        json={"device_ids": ["99999999"]},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert body["data"]["imported"] == 0


# ---- POST /api/cloud/logout ----


@pytest.mark.asyncio
async def test_cloud_logout(test_client, mock_cloud_client):
    """POST /api/cloud/logout should succeed and clear session."""
    resp = await test_client.post("/api/cloud/logout")
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert body["data"]["message"] == "Logged out"
