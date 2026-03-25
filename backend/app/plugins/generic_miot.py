"""Generic MIoT plugin that works with any device via its spec."""

import logging

from app.models.miot import DeviceSpec
from app.models.schemas import CommandResult
from app.plugins.base import DevicePlugin

logger = logging.getLogger(__name__)


class GenericMiotPlugin(DevicePlugin):
    """Generic plugin that handles any MIoT device using its spec.

    This is the fallback plugin used when no device-specific plugin matches.
    It reads all readable properties from the spec and delegates all
    operations directly to device_comm.
    """

    @property
    def device_type(self) -> str:
        return "generic"

    @property
    def supported_models(self) -> list[str]:
        return ["*"]

    async def get_status(
        self,
        device_comm,
        ip: str,
        token: str,
        spec: DeviceSpec | None = None,
    ) -> CommandResult:
        """Query all readable properties from the device spec.

        Builds a props list from the spec's readable properties and
        calls device_comm.get_properties.
        """
        if spec is None:
            return CommandResult(
                success=False, error="No spec available for generic status query"
            )

        # Build props list from all readable properties in the spec
        props = []
        for service in spec.services:
            for prop in service.properties:
                if "read" in prop.access:
                    props.append(
                        {
                            "did": f"{service.iid}-{prop.iid}",
                            "siid": service.iid,
                            "piid": prop.iid,
                        }
                    )

        if not props:
            return CommandResult(success=True, data={})

        try:
            results = await device_comm.get_properties(ip, token, props)
            # Convert to siid-piid keyed dict
            data = {}
            for item in results:
                key = f"{item['siid']}-{item['piid']}"
                if item.get("code", 0) == 0:
                    data[key] = item.get("value")
            return CommandResult(success=True, data=data)
        except Exception as e:
            logger.error("Failed to get status for %s: %s", ip, e)
            return CommandResult(success=False, error=str(e))

    async def set_property(
        self,
        device_comm,
        ip: str,
        token: str,
        siid: int,
        piid: int,
        value,
    ) -> CommandResult:
        """Directly delegate to device_comm.set_property."""
        try:
            result = await device_comm.set_property(ip, token, siid, piid, value)
            return CommandResult(success=True, data=result)
        except Exception as e:
            logger.error(
                "Failed to set property %d-%d for %s: %s", siid, piid, ip, e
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
        """Directly delegate to device_comm.call_action."""
        try:
            result = await device_comm.call_action(ip, token, siid, aiid, params)
            return CommandResult(success=True, data=result)
        except Exception as e:
            logger.error(
                "Failed to call action %d-%d for %s: %s", siid, aiid, ip, e
            )
            return CommandResult(success=False, error=str(e))
