"""Configuration loader with environment variable interpolation."""

import os
import re
from pathlib import Path
from typing import Any, Optional

import yaml
from pydantic import BaseModel, Field, field_validator


class ClaudeConfig(BaseModel):
    """Claude AI configuration."""

    model: str = Field(default="sonnet", description="Claude model to use")
    timeout: int = Field(default=300, ge=1, le=3600, description="Execution timeout in seconds")


class MCPConfig(BaseModel):
    """MCP server configuration."""

    config_path: str = Field(default="config/.mcp.json", description="Path to MCP config file")


class SchedulerConfig(BaseModel):
    """Scheduler configuration."""

    timezone: str = Field(default="UTC", description="Scheduler timezone")
    max_workers: int = Field(default=3, ge=1, le=10, description="Maximum concurrent workers")

    @field_validator("timezone")
    @classmethod
    def validate_timezone(cls, v: str) -> str:
        """Validate timezone string."""
        try:
            import zoneinfo

            zoneinfo.ZoneInfo(v)
        except Exception:
            raise ValueError(f"Invalid timezone: {v}")
        return v


class DatabaseConfig(BaseModel):
    """Database configuration."""

    url: str = Field(default="sqlite:///data/openmate.db", description="Database connection URL")
    echo: bool = Field(default=False, description="Echo SQL statements")


class APIConfig(BaseModel):
    """API server configuration."""

    host: str = Field(default="0.0.0.0", description="API server host")
    port: int = Field(default=8000, ge=1, le=65535, description="API server port")
    cors_origins: list[str] = Field(
        default=["http://localhost:5173"], description="Allowed CORS origins"
    )


class DingTalkConfig(BaseModel):
    """DingTalk integration configuration."""

    enabled: bool = Field(default=False, description="Enable DingTalk integration")
    client_id: str = Field(default="", description="DingTalk Client ID (AppKey)")
    client_secret: str = Field(default="", description="DingTalk Client Secret (AppSecret)")


class Settings(BaseModel):
    """Global application settings."""

    claude: ClaudeConfig = Field(default_factory=ClaudeConfig)
    mcp: MCPConfig = Field(default_factory=MCPConfig)
    scheduler: SchedulerConfig = Field(default_factory=SchedulerConfig)
    database: DatabaseConfig = Field(default_factory=DatabaseConfig)
    api: Optional[APIConfig] = Field(default=None, description="API configuration (optional)")
    dingtalk: DingTalkConfig = Field(default_factory=DingTalkConfig, description="DingTalk configuration")


class TaskDefinition(BaseModel):
    """Task definition from configuration."""

    id: str
    name: str
    description: str = ""
    enabled: bool = True
    schedule_type: str = Field(pattern="^(cron|interval|none)$")
    schedule_expression: str = ""
    system_prompt: str = ""
    user_prompt_template: str = ""
    output_format: str = Field(default="text", pattern="^(text|json)$")
    json_schema: Optional[dict[str, Any]] = None
    timeout: int = Field(default=300, ge=1, le=3600)
    max_retries: int = Field(default=0, ge=0, le=5)
    retry_delay: int = Field(default=60, ge=1, le=3600)
    retry_on_failure: bool = False
    claude_model: str = Field(default="sonnet")
    required_env_vars: list[str] = Field(default_factory=list)


class TasksConfig(BaseModel):
    """Tasks configuration."""

    tasks: list[TaskDefinition] = Field(default_factory=list)


class MCPServerConfig(BaseModel):
    """MCP server configuration."""

    command: str
    args: list[str] = Field(default_factory=list)
    env: dict[str, str] = Field(default_factory=dict)


class MCPServersConfig(BaseModel):
    """MCP servers configuration."""

    mcpServers: dict[str, MCPServerConfig] = Field(default_factory=dict)


class ConfigLoader:
    """Load and validate configuration from YAML files."""

    def __init__(self, config_dir: Optional[Path] = None):
        """
        Initialize config loader.

        Args:
            config_dir: Path to configuration directory. Defaults to ./config
        """
        self.config_dir = config_dir or Path("config")

    def _interpolate_env_vars(self, data: Any) -> Any:
        """
        Recursively interpolate environment variables in strings.

        Supports patterns:
        - ${VAR} - Required environment variable
        - ${VAR:-default} - Optional with default value

        Args:
            data: Data structure to interpolate

        Returns:
            Data with environment variables replaced
        """
        if isinstance(data, str):
            pattern = r"\$\{([^}:]+)(:-([^}]*))?\}"

            def replace_env(match: re.Match[str]) -> str:
                var_name = match.group(1)
                default = match.group(3) if match.group(3) is not None else ""
                return os.environ.get(var_name, default)

            return re.sub(pattern, replace_env, data)

        elif isinstance(data, dict):
            return {k: self._interpolate_env_vars(v) for k, v in data.items()}

        elif isinstance(data, list):
            return [self._interpolate_env_vars(item) for item in data]

        return data

    def load_settings(self, filename: str = "settings.yaml") -> Settings:
        """
        Load global settings from YAML file.

        Args:
            filename: Name of settings file

        Returns:
            Validated Settings object

        Raises:
            FileNotFoundError: If config file doesn't exist
            ValueError: If config is invalid
        """
        config_path = self.config_dir / filename

        if not config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")

        with open(config_path) as f:
            raw_data = yaml.safe_load(f)

        if not raw_data:
            raw_data = {}

        # Interpolate environment variables
        data = self._interpolate_env_vars(raw_data)

        # Validate with Pydantic
        return Settings(**data)

    def load_tasks(self, filename: str = "tasks.yaml") -> TasksConfig:
        """
        Load task definitions from YAML file.

        Args:
            filename: Name of tasks file

        Returns:
            Validated TasksConfig object

        Raises:
            FileNotFoundError: If config file doesn't exist
            ValueError: If config is invalid
        """
        config_path = self.config_dir / filename

        if not config_path.exists():
            # Return empty config if file doesn't exist
            return TasksConfig()

        with open(config_path) as f:
            raw_data = yaml.safe_load(f)

        if not raw_data:
            return TasksConfig()

        # Interpolate environment variables
        data = self._interpolate_env_vars(raw_data)

        # Validate with Pydantic
        return TasksConfig(**data)

    def load_mcp_config(self, filename: str = ".mcp.json") -> MCPServersConfig:
        """
        Load MCP server configuration from JSON file.

        Args:
            filename: Name of MCP config file

        Returns:
            Validated MCPServersConfig object

        Raises:
            FileNotFoundError: If config file doesn't exist
            ValueError: If config is invalid
        """
        import json

        config_path = self.config_dir / filename

        if not config_path.exists():
            # Return empty config if file doesn't exist
            return MCPServersConfig()

        with open(config_path) as f:
            raw_data = json.load(f)

        if not raw_data:
            return MCPServersConfig()

        # Interpolate environment variables
        data = self._interpolate_env_vars(raw_data)

        # Validate with Pydantic
        return MCPServersConfig(**data)
