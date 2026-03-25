"""Async wrapper around python-miio for MIoT device communication.

This is the ONLY module that directly imports miio.
All other modules interact with devices through this abstraction.
"""

import asyncio
import logging
from concurrent.futures import ThreadPoolExecutor

from miio import MiotDevice
from miio.exceptions import DeviceException

from app.config import settings

logger = logging.getLogger(__name__)

_thread_pool = ThreadPoolExecutor(max_workers=settings.thread_pool_size)


def _get_loop():
    return asyncio.get_event_loop()


async def send_handshake(ip: str) -> dict | None:
    """Send miio handshake to discover device info."""

    def _handshake():
        from miio import Device

        try:
            d = Device(ip=ip)
            d.send_handshake()
            return {
                "ip": ip,
                "device_id": str(d.device_id) if d.device_id else None,
            }
        except DeviceException as e:
            logger.debug("Handshake failed for %s: %s", ip, e)
            return None

    return await _get_loop().run_in_executor(_thread_pool, _handshake)


async def get_device_info(ip: str, token: str) -> dict:
    """Get basic device info (model, firmware, etc.)."""

    def _info():
        device = MiotDevice(ip=ip, token=token)
        info = device.info()
        return {
            "model": info.model,
            "firmware_version": info.firmware_version,
            "hardware_version": info.hardware_version,
            "mac": info.mac_address,
        }

    return await _get_loop().run_in_executor(_thread_pool, _info)


async def get_properties(
    ip: str, token: str, props: list[dict]
) -> list[dict]:
    """Get MIoT properties.

    Args:
        props: List of {"did": str, "siid": int, "piid": int}
    Returns:
        List of {"did": str, "siid": int, "piid": int, "value": any, "code": int}
    """

    def _get():
        device = MiotDevice(ip=ip, token=token)
        return device.get_properties(props)

    return await _get_loop().run_in_executor(_thread_pool, _get)


async def set_property(
    ip: str, token: str, siid: int, piid: int, value
) -> dict:
    """Set a single MIoT property."""

    def _set():
        device = MiotDevice(ip=ip, token=token)
        return device.set_property_by(siid=siid, piid=piid, value=value)

    return await _get_loop().run_in_executor(_thread_pool, _set)


async def call_action(
    ip: str, token: str, siid: int, aiid: int, params: list | None = None
) -> dict:
    """Call a MIoT action."""

    def _call():
        device = MiotDevice(ip=ip, token=token)
        return device.call_action_by(siid=siid, aiid=aiid, params=params or [])

    return await _get_loop().run_in_executor(_thread_pool, _call)


async def check_alive(ip: str, token: str) -> bool:
    """Check if device is reachable."""
    try:
        await get_device_info(ip, token)
        return True
    except Exception:
        return False
