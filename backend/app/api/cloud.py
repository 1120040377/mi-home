"""Cloud API endpoints for Xiaomi cloud login, QR scan, and device import."""

import json
import logging
from pathlib import Path

from fastapi import APIRouter, Depends
from sqlmodel.ext.asyncio.session import AsyncSession

from app.api.discovery import lan_scan
from app.core.cloud_client import cloud_client
from app.core.device_manager import device_manager
from app.db.engine import get_session
from app.models.schemas import CloudImport, CloudLogin, CommandResult

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/cloud", tags=["cloud"])


# ── Login Status ──────────────────────────────────────

@router.get("/status", response_model=CommandResult)
async def cloud_status() -> CommandResult:
    """Check cloud login status."""
    return CommandResult(success=True, data={"logged_in": cloud_client.is_logged_in})

CLOUD_DEVICES_FILE = Path("./data/cloud_devices.json")


# ── QR Code Login ──────────────────────────────────────

@router.post("/qr/start", response_model=CommandResult)
async def qr_start() -> CommandResult:
    """Get QR code URL for scan login."""
    try:
        result = await cloud_client.qr_start()
        return CommandResult(success=True, data=result)
    except Exception as e:
        logger.error("QR start error: %s", e)
        return CommandResult(success=False, error=str(e))


@router.get("/qr/poll", response_model=CommandResult)
async def qr_poll() -> CommandResult:
    """Poll for QR scan result."""
    try:
        result = await cloud_client.qr_poll()
        return CommandResult(success=True, data=result)
    except Exception as e:
        logger.error("QR poll error: %s", e)
        return CommandResult(success=False, error=str(e))


# ── Password Login ─────────────────────────────────────

@router.post("/login", response_model=CommandResult)
async def cloud_login(body: CloudLogin) -> CommandResult:
    """Login to Xiaomi cloud via username/password."""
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


# ── Device List ────────────────────────────────────────

@router.get("/devices", response_model=CommandResult)
async def cloud_devices(region: str | None = None) -> CommandResult:
    """Get device list from cloud or local file."""
    if cloud_client.is_logged_in:
        try:
            devices = await cloud_client.get_devices(region=region)
            return CommandResult(success=True, data={"devices": devices, "source": "cloud"})
        except Exception as e:
            logger.error("Cloud devices error: %s", e)

    # Fallback: local file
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

    return CommandResult(success=False, error="未登录且无本地设备文件。请先扫码登录或运行 token_extractor。")


# ── Auto Import (cloud + LAN match) ───────────────────

@router.post("/auto-import", response_model=CommandResult)
async def cloud_auto_import(
    region: str = "cn",
    session: AsyncSession = Depends(get_session),
) -> CommandResult:
    """Fetch cloud devices, scan LAN, match, and return merged list."""
    try:
        # 1. Get cloud devices
        cloud_devs = []
        if cloud_client.is_logged_in:
            cloud_devs = await cloud_client.fetch_devices(region)
        elif CLOUD_DEVICES_FILE.exists():
            raw = json.loads(CLOUD_DEVICES_FILE.read_text(encoding="utf-8"))
            cloud_devs = [d for d in raw if isinstance(d, dict)]

        if not cloud_devs:
            return CommandResult(success=False, error="无云端设备数据")

        # 2. Scan LAN
        lan_devs = await lan_scan(timeout=5.0)
        lan_by_ip = {d["ip"]: d for d in lan_devs}

        # 3. Match and merge
        merged = []
        for dev in cloud_devs:
            ip = dev.get("ip", dev.get("localip", ""))
            token = dev.get("token", "")
            did = str(dev.get("did", ""))
            model = dev.get("model", "")
            name = dev.get("name", "")
            mac = dev.get("mac", "")

            lan_match = lan_by_ip.get(ip) if ip else None

            merged.append({
                "did": did,
                "name": name,
                "model": model,
                "ip": ip,
                "token": token,
                "mac": mac,
                "lan_found": lan_match is not None,
                "has_ip": bool(ip),
                "has_token": bool(token) and token != "0" * 32,
            })

        return CommandResult(success=True, data={
            "devices": merged,
            "cloud_count": len(cloud_devs),
            "lan_count": len(lan_devs),
        })
    except Exception as e:
        logger.error("Auto import error: %s", e)
        return CommandResult(success=False, error=str(e))


# ── Import Selected ────────────────────────────────────

@router.post("/import", response_model=CommandResult)
async def cloud_import(
    body: CloudImport, session: AsyncSession = Depends(get_session)
) -> CommandResult:
    """Import selected devices to local database."""
    try:
        devices = []
        if cloud_client.is_logged_in:
            devices = await cloud_client.get_devices()
        elif CLOUD_DEVICES_FILE.exists():
            raw = json.loads(CLOUD_DEVICES_FILE.read_text(encoding="utf-8"))
            devices = [d for d in raw if isinstance(d, dict)]
        else:
            return CommandResult(success=False, error="无设备数据源")

        cloud_map = {str(d.get("did", "")): d for d in devices}

        imported = 0
        skipped = []
        for did in body.device_ids:
            dev = cloud_map.get(did)
            if not dev:
                skipped.append({"did": did, "reason": "not_found"})
                continue

            token = dev.get("token", "")
            ip = dev.get("ip", dev.get("localip", ""))
            if not token or token == "0" * 32:
                skipped.append({"did": did, "reason": "no_token"})
                continue
            if not ip:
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
            data={"imported": imported, "total_requested": len(body.device_ids), "skipped": skipped},
        )
    except Exception as e:
        logger.error("Cloud import error: %s", e)
        return CommandResult(success=False, error=str(e))


# ── Logout ─────────────────────────────────────────────

@router.post("/logout", response_model=CommandResult)
async def cloud_logout() -> CommandResult:
    """Logout from Xiaomi cloud."""
    await cloud_client.logout()
    return CommandResult(success=True, data={"message": "Logged out"})
