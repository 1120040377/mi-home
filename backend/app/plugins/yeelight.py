"""Yeelight light plugin for yeelink.light.* devices."""

import logging

from app.models.miot import DeviceSpec
from app.models.schemas import CommandResult
from app.plugins.base import DevicePlugin

logger = logging.getLogger(__name__)

# Common Yeelight properties (siid=2: Light service)
_LIGHT_PROPS = [
    {"did": "2-1", "siid": 2, "piid": 1},  # power (bool)
    {"did": "2-2", "siid": 2, "piid": 2},  # brightness (uint8, 1-100)
    {"did": "2-3", "siid": 2, "piid": 3},  # color_temperature (uint32)
]

# Mapping from siid-piid to friendly names
_STATUS_KEY_MAP = {
    "2-1": "power",
    "2-2": "brightness",
    "2-3": "color_temp",
}


class YeelightPlugin(DevicePlugin):
    """Plugin for Yeelight smart lights.

    Handles yeelink.light.* devices with optimized status queries
    for common light properties (power, brightness, color temperature).
    """

    @property
    def device_type(self) -> str:
        return "light"

    @property
    def supported_models(self) -> list[str]:
        return ["yeelink.light.*"]

    async def get_status(
        self,
        device_comm,
        ip: str,
        token: str,
        spec: DeviceSpec | None = None,
    ) -> CommandResult:
        """Query common light properties: power, brightness, color_temperature."""
        try:
            results = await device_comm.get_properties(ip, token, _LIGHT_PROPS)
            # Build raw siid-piid dict
            raw_data = {}
            for item in results:
                key = f"{item['siid']}-{item['piid']}"
                if item.get("code", 0) == 0:
                    raw_data[key] = item.get("value")

            # Transform to friendly names
            data = self.transform_status(raw_data)
            return CommandResult(success=True, data=data)
        except Exception as e:
            logger.error("Failed to get Yeelight status for %s: %s", ip, e)
            return CommandResult(success=False, error=str(e))

    def transform_status(self, raw_status: dict) -> dict:
        """Map siid-piid keys to friendly names.

        Returns:
            {"power": bool, "brightness": int, "color_temp": int}
        """
        friendly = {}
        for raw_key, value in raw_status.items():
            friendly_key = _STATUS_KEY_MAP.get(raw_key, raw_key)
            friendly[friendly_key] = value
        return friendly

    async def set_property(
        self,
        device_comm,
        ip: str,
        token: str,
        siid: int,
        piid: int,
        value,
    ) -> CommandResult:
        """Set a Yeelight property via device_comm."""
        try:
            result = await device_comm.set_property(ip, token, siid, piid, value)
            return CommandResult(success=True, data=result)
        except Exception as e:
            logger.error(
                "Failed to set Yeelight property %d-%d for %s: %s",
                siid, piid, ip, e,
            )
            return CommandResult(success=False, error=str(e))

    async def call_action(
        self,
        device_comm,
        ip: str,
        token: str,
        siid: int,
        aiid: int,
        params: list | None = None,
    ) -> CommandResult:
        """Call a Yeelight action via device_comm."""
        try:
            result = await device_comm.call_action(ip, token, siid, aiid, params)
            return CommandResult(success=True, data=result)
        except Exception as e:
            logger.error(
                "Failed to call Yeelight action %d-%d for %s: %s",
                siid, aiid, ip, e,
            )
            return CommandResult(success=False, error=str(e))
