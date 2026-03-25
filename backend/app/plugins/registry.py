"""Plugin registry for device-specific plugins."""

import fnmatch
import logging

from app.plugins.base import DevicePlugin

logger = logging.getLogger(__name__)


class PluginRegistry:
    """Registry that maps device models to their plugins."""

    def __init__(self):
        self._plugins: list[DevicePlugin] = []
        self._generic: DevicePlugin | None = None

    def register(self, plugin_class: type[DevicePlugin]) -> None:
        """Register a plugin class.

        Args:
            plugin_class: A DevicePlugin subclass to instantiate and register.
        """
        instance = plugin_class()
        # If this is a catch-all plugin (supports ["*"]), store as generic fallback
        if instance.supported_models == ["*"]:
            self._generic = instance
            logger.info("Registered generic plugin: %s", plugin_class.__name__)
        else:
            self._plugins.append(instance)
            logger.info(
                "Registered plugin: %s (models: %s)",
                plugin_class.__name__,
                instance.supported_models,
            )

    def get_plugin(self, model: str) -> DevicePlugin:
        """Get the best matching plugin for a device model.

        Matches against supported_models patterns using fnmatch wildcards.
        Falls back to GenericMiotPlugin if no specific match found.

        Args:
            model: Device model string, e.g. "yeelink.light.strip2".

        Returns:
            A DevicePlugin instance.
        """
        for plugin in self._plugins:
            for pattern in plugin.supported_models:
                if fnmatch.fnmatch(model, pattern):
                    logger.debug(
                        "Model '%s' matched plugin '%s' (pattern: '%s')",
                        model,
                        plugin.__class__.__name__,
                        pattern,
                    )
                    return plugin

        logger.debug(
            "No specific plugin for model '%s', using generic fallback", model
        )
        if self._generic is None:
            # Lazy import to avoid circular dependency
            from app.plugins.generic_miot import GenericMiotPlugin

            self._generic = GenericMiotPlugin()
        return self._generic


# Global plugin registry singleton
plugin_registry = PluginRegistry()


def _register_builtin_plugins() -> None:
    """Register all built-in plugins."""
    from app.plugins.generic_miot import GenericMiotPlugin
    from app.plugins.yeelight import YeelightPlugin

    plugin_registry.register(GenericMiotPlugin)
    plugin_registry.register(YeelightPlugin)


_register_builtin_plugins()
