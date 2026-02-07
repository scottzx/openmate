"""Pydantic schemas for execution history API."""

from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class ExecutionStatus(str, Enum):
    """Execution status enum."""

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    TIMEOUT = "timeout"
    CANCELLED = "cancelled"


class ExecutionResponse(BaseModel):
    """Schema for execution response."""

    id: str
    task_id: str
    status: ExecutionStatus
    attempt_number: int
    claude_session_id: str | None
    scheduled_at: datetime
    started_at: datetime | None
    completed_at: datetime | None
    duration_seconds: int | None
    output_text: str | None
    output_json: dict[str, Any] | None
    error_message: str | None
    retry_scheduled_at: datetime | None
    created_at: datetime

    class Config:
        """Pydantic config."""

        from_attributes = True


class ExecutionListResponse(BaseModel):
    """Schema for execution list response."""

    executions: list[ExecutionResponse]
    total: int
    page: int = 1
    page_size: int = 100


class ExecutionCreateRequest(BaseModel):
    """Schema for creating an execution (manual trigger)."""

    task_id: str = Field(..., description="Task ID to execute")


class ResumeMode(str, Enum):
    """Resume mode enum."""

    CONTINUE = "continue"
    RETRY = "retry"
    BRANCH = "branch"


class ResumeRequest(BaseModel):
    """Schema for resuming an execution."""

    mode: ResumeMode = Field(
        default=ResumeMode.CONTINUE,
        description="Resume mode: continue (resume session), retry (re-run), or branch (new with context)",
    )
    user_message: str | None = Field(
        None, description="Additional user message for continue mode"
    )


class ExecutionLogResponse(BaseModel):
    """Schema for execution log response."""

    id: int
    execution_id: str
    log_line: str
    timestamp: datetime
    stream_type: str
    sequence_number: int

    class Config:
        """Pydantic config."""

        from_attributes = True
