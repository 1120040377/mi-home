"""Cloud API endpoints for Xiaomi cloud login and device retrieval."""

import json
import logging
from pathlib import Path

from fastapi import APIRouter, Depends
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.cloud_client import cloud_client
from app.core.device_manager import device_manager
from app.db.engine import get_session
from app.models.schemas import CloudImport, CloudLogin, CommandResult

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/cloud", tags=["cloud"])

CLOUD_DEVICES_FILE = Path("./data/cloud_devices.json")


@router.post("/login", response_model=CommandResult)
async def cloud_login(body: CloudLogin) -> CommandResult:
    """Login to Xiaomi cloud account."""
    try:
        await cloud_client.login(
            username=body.username,
            password=body.password,
            region=body.region,
        )
        return CommandResult(success=True, data={"message": "Login successful"})
    except Exception as e:
        logger.error("Cloud login error: %s", e)
        return CommandResult(success=False, error=str(e))


@router.get("/devices", response_model=CommandResult)
async def cloud_devices(region: str | None = None) -> CommandResult:
    """Get device list from cloud or local file."""
    # Try cloud client first
    if cloud_client.is_logged_in:
        try:
            devices = await cloud_client.get_devices(region=region)
            return CommandResult(success=True, data={"devices": devices})
        except Exception as e:
            logger.error("Cloud devices error: %s", e)

    # Fallback: load from local file (saved by token extractor)
    if CLOUD_DEVICES_FILE.exists():
        try:
            raw = json.loads(CLOUD_DEVICES_FILE.read_text(encoding="utf-8"))
            devices = []
            for dev in raw:
                if isinstance(dev, dict):
                    devices.append({
                        "did": str(dev.get("did", "")),
                        "name": dev.get("name", ""),
                        "model": dev.get("model", ""),
                        "ip": dev.get("ip", ""),
                        "token": dev.get("token", ""),
                        "is_online": bool(dev.get("ip")),
                        "mac": dev.get("mac", ""),
                    })
            return CommandResult(success=True, data={"devices": devices, "source": "local_file"})
        except Exception as e:
            logger.error("Failed to load local device file: %s", e)

    return CommandResult(success=False, error="未登录且无本地设备文件。请先用 token_extractor 获取设备数据。")


@router.post("/import", response_model=CommandResult)
async def cloud_import(
    body: CloudImport, session: AsyncSession = Depends(get_session)
) -> CommandResult:
    """Import devices from cloud or local file to database."""
    try:
        # Get device list from cloud or local file
        devices = []
        if cloud_client.is_logged_in:
            devices = await cloud_client.get_devices()
        elif CLOUD_DEVICES_FILE.exists():
            raw = json.loads(CLOUD_DEVICES_FILE.read_text(encoding="utf-8"))
            devices = [d for d in raw if isinstance(d, dict)]
        else:
            return CommandResult(success=False, error="无设备数据源")

        # Build lookup by did
        cloud_map = {str(d.get("did", "")): d for d in devices}

        imported = 0
        skipped = []
        for did in body.device_ids:
            dev = cloud_map.get(did)
            if not dev:
                logger.warning("Device %s not found in device list", did)
                skipped.append({"did": did, "reason": "not_found"})
                continue

            token = dev.get("token", "")
            ip = dev.get("ip", dev.get("localip", ""))
            if not token or token == "0" * 32:
                logger.warning("Device %s has no valid token, skipping", did)
                skipped.append({"did": did, "reason": "no_token"})
                continue
            if not ip:
                logger.warning("Device %s has no IP, skipping", did)
                skipped.append({"did": did, "reason": "no_ip"})
                continue

            await device_manager.add_device(
                session,
                ip=ip,
                token=token,
                model=dev.get("model", ""),
                name=dev.get("name", ""),
            )
            imported += 1

        return CommandResult(
            success=True,
            data={
                "imported": imported,
                "total_requested": len(body.device_ids),
                "skipped": skipped,
            },
        )
    except Exception as e:
        logger.error("Cloud import error: %s", e)
        return CommandResult(success=False, error=str(e))


@router.post("/logout", response_model=CommandResult)
async def cloud_logout() -> CommandResult:
    """Logout from Xiaomi cloud."""
    await cloud_client.logout()
    return CommandResult(success=True, data={"message": "Logged out"})
