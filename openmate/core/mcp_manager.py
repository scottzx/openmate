"""MCP server configuration manager."""

from pathlib import Path
from typing import Any

from openmate.core.config import ConfigLoader, MCPServersConfig
from openmate.utils.exceptions import ConfigurationError
from openmate.utils.logger import get_logger

logger = get_logger(__name__)


class MCPManager:
    """Manage MCP server configuration."""

    def __init__(self, config_dir: Path | None = None):
        """
        Initialize MCP manager.

        Args:
            config_dir: Path to configuration directory
        """
        self.config_dir = config_dir or Path("config")
        self.loader = ConfigLoader(self.config_dir)
        self._config: MCPServersConfig | None = None

    def load_config(self) -> MCPServersConfig:
        """
        Load MCP configuration.

        Returns:
            MCP servers configuration

        Raises:
            ConfigurationError: If config is invalid
        """
        try:
            self._config = self.loader.load_mcp_config()
            logger.info(f"Loaded {len(self._config.mcpServers)} MCP servers")
            return self._config
        except Exception as e:
            raise ConfigurationError(f"Failed to load MCP config: {e}") from e

    @property
    def config(self) -> MCPServersConfig:
        """
        Get MCP configuration (lazy loaded).

        Returns:
            MCP servers configuration
        """
        if self._config is None:
            self.load_config()
        return self._config

    def get_config_path(self) -> Path:
        """
        Get path to MCP configuration file.

        Returns:
            Path to .mcp.json file
        """
        return self.config_dir / ".mcp.json"

    def get_servers(self) -> dict[str, Any]:
        """
        Get all configured MCP servers.

        Returns:
            Dictionary of server configurations
        """
        return self.config.mcpServers

    def get_server(self, name: str) -> dict[str, Any] | None:
        """
        Get specific MCP server configuration.

        Args:
            name: Server name

        Returns:
            Server configuration or None
        """
        servers = self.config.mcpServers
        return servers.get(name)

    def validate_server(self, name: str, config: dict[str, Any]) -> bool:
        """
        Validate MCP server configuration.

        Args:
            name: Server name
            config: Server configuration

        Returns:
            True if valid
        """
        required_fields = ["command"]
        return all(field in config for field in required_fields)

    def get_server_count(self) -> int:
        """
        Get number of configured servers.

        Returns:
            Number of servers
        """
        return len(self.config.mcpServers)
