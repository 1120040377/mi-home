"""Tests for the /api/health endpoint."""

import pytest


@pytest.mark.asyncio
async def test_health_endpoint(test_client):
    """GET /api/health should return 200 with status ok and devices_count 0."""
    resp = await test_client.get("/api/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["devices_count"] == 0
