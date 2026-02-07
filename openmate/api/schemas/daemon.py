"""Pydantic schemas for daemon control API."""

from enum import Enum

from pydantic import BaseModel, Field


class DaemonStatus(str, Enum):
    """Daemon status enum."""

    RUNNING = "running"
    STOPPED = "stopped"
    UNKNOWN = "unknown"


class DaemonStatusResponse(BaseModel):
    """Schema for daemon status response."""

    status: DaemonStatus = Field(..., description="Daemon status")
    pid: int | None = Field(None, description="Process ID if running")
    uptime_seconds: int | None = Field(None, description="Uptime in seconds if running")
    active_jobs: int = Field(default=0, description="Number of active scheduled jobs")


class DaemonStartRequest(BaseModel):
    """Schema for starting daemon."""

    foreground: bool = Field(
        default=False, description="Run in foreground (don't daemonize)"
    )


class DaemonOperationResponse(BaseModel):
    """Schema for daemon operation response."""

    success: bool
    message: str
    pid: int | None = None
