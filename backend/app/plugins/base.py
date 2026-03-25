"""Plugin abstract base class for device-specific logic."""

from abc import ABC, abstractmethod

from app.models.miot import DeviceSpec
from app.models.schemas import CommandResult


class DevicePlugin(ABC):
    """Abstract base class for device plugins.

    Each plugin handles a specific type of device, providing
    device-specific status queries, property setting, and action calls.
    """

    @property
    @abstractmethod
    def device_type(self) -> str:
        """Device type identifier, e.g. 'light', 'switch', 'sensor'."""
        ...

    @property
    @abstractmethod
    def supported_models(self) -> list[str]:
        """List of supported model patterns. Supports wildcards like 'yeelink.light.*'."""
        ...

    @abstractmethod
    async def get_status(
        self,
        device_comm,
        ip: str,
        token: str,
        spec: DeviceSpec | None = None,
    ) -> CommandResult:
        """Query device status.

        Args:
            device_comm: The device_comm module for communicating with devices.
            ip: Device IP address.
            token: Device token.
            spec: Optional MIoT spec for the device.

        Returns:
            CommandResult with status data.
        """
        ...

    @abstractmethod
    async def set_property(
        self,
        device_comm,
        ip: str,
        token: str,
        siid: int,
        piid: int,
        value,
    ) -> CommandResult:
        """Set a device property.

        Args:
            device_comm: The device_comm module for communicating with devices.
            ip: Device IP address.
            token: Device token.
            siid: Service ID.
            piid: Property ID.
            value: The value to set.

        Returns:
            CommandResult indicating success or failure.
        """
        ...

    @abstractmethod
    async def call_action(
        self,
        device_comm,
        ip: str,
        token: str,
        siid: int,
        aiid: int,
        params: list | None = None,
    ) -> CommandResult:
        """Call a device action.

        Args:
            device_comm: The device_comm module for communicating with devices.
            ip: Device IP address.
            token: Device token.
            siid: Service ID.
            aiid: Action ID.
            params: Optional action parameters.

        Returns:
            CommandResult indicating success or failure.
        """
        ...

    def transform_status(self, raw_status: dict) -> dict:
        """Transform raw siid-piid status into friendly key names.

        Override this in subclasses to provide human-readable status keys.
        Default implementation returns raw status as-is.

        Args:
            raw_status: Dict with "siid-piid" keys and their values.

        Returns:
            Dict with friendly key names.
        """
        return raw_status
