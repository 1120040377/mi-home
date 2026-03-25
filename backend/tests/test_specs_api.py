"""Tests for the /api/specs endpoints."""

import pytest


@pytest.mark.asyncio
async def test_get_spec_success(test_client, mock_spec_manager):
    """GET /api/specs/yeelink.light.test should return the mocked spec."""
    resp = await test_client.get("/api/specs/yeelink.light.test")
    assert resp.status_code == 200
    body = resp.json()
    assert body["type"] == "urn:miot-spec-v2:device:light:yeelink"
    assert body["description"] == "Test Light"
    assert len(body["services"]) >= 1


@pytest.mark.asyncio
async def test_get_spec_not_found(test_client, mock_spec_manager):
    """GET /api/specs/nonexistent.model should return 404."""
    resp = await test_client.get("/api/specs/nonexistent.model")
    assert resp.status_code == 404
    body = resp.json()
    assert "not found" in body["detail"].lower() or "nonexistent.model" in body["detail"]


@pytest.mark.asyncio
async def test_spec_response_structure(test_client, mock_spec_manager):
    """The spec response should contain services with properties and actions."""
    resp = await test_client.get("/api/specs/yeelink.light.test")
    assert resp.status_code == 200
    body = resp.json()

    # Top-level keys
    assert "type" in body
    assert "description" in body
    assert "services" in body

    # Service structure
    service = body["services"][0]
    assert "iid" in service
    assert "type" in service
    assert "description" in service
    assert "properties" in service
    assert "actions" in service

    # Property structure
    assert len(service["properties"]) >= 2
    prop_switch = service["properties"][0]
    assert "iid" in prop_switch
    assert "description" in prop_switch
    assert "format" in prop_switch
    assert "access" in prop_switch
    assert prop_switch["format"] == "bool"
    assert "read" in prop_switch["access"]

    prop_brightness = service["properties"][1]
    assert prop_brightness["format"] == "uint8"
    assert prop_brightness["value_range"] is not None
    assert prop_brightness["value_range"]["min"] == 1
    assert prop_brightness["value_range"]["max"] == 100
    assert prop_brightness["unit"] == "percentage"
