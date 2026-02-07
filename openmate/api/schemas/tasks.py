"""Pydantic schemas for task management API."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field, field_validator


class TaskBase(BaseModel):
    """Base task schema."""

    name: str = Field(..., min_length=1, max_length=200, description="Task name")
    description: str = Field(default="", max_length=1000, description="Task description")
    enabled: bool = Field(default=True, description="Whether task is enabled")
    schedule_type: str = Field(
        default="none",
        pattern="^(cron|interval|none)$",
        description="Schedule type",
    )
    schedule_expression: str = Field(default="", description="Schedule expression")
    system_prompt: str = Field(default="", description="System prompt for Claude")
    user_prompt_template: str = Field(default="", description="User prompt template")
    output_format: str = Field(
        default="text",
        pattern="^(text|json)$",
        description="Output format",
    )
    json_schema: dict[str, Any] | None = Field(default=None, description="JSON schema for validation")
    timeout: int = Field(default=300, ge=1, le=3600, description="Execution timeout (seconds)")
    max_retries: int = Field(default=0, ge=0, le=5, description="Maximum retry attempts")
    retry_delay: int = Field(default=60, ge=1, le=3600, description="Retry delay (seconds)")
    retry_on_failure: bool = Field(default=False, description="Whether to retry on failure")
    claude_model: str = Field(default="sonnet", description="Claude model to use")
    required_env_vars: list[str] = Field(default_factory=list, description="Required environment variables")


class TaskCreate(TaskBase):
    """Schema for creating a task."""

    id: str = Field(..., min_length=1, max_length=50, description="Task ID")

    @field_validator("schedule_expression")
    @classmethod
    def validate_schedule_expression(cls, v: str, info) -> str:
        """Validate schedule expression matches schedule type."""
        schedule_type = info.data.get("schedule_type", "none")

        if schedule_type == "none" and v:
            raise ValueError("schedule_expression must be empty for schedule_type 'none'")

        if schedule_type in ("cron", "interval") and not v:
            raise ValueError(f"schedule_expression required for schedule_type '{schedule_type}'")

        return v


class TaskUpdate(BaseModel):
    """Schema for updating a task."""

    name: str | None = Field(None, min_length=1, max_length=200)
    description: str | None = Field(None, max_length=1000)
    enabled: bool | None = None
    schedule_type: str | None = Field(None, pattern="^(cron|interval|none)$")
    schedule_expression: str | None = None
    system_prompt: str | None = None
    user_prompt_template: str | None = None
    output_format: str | None = Field(None, pattern="^(text|json)$")
    json_schema: dict[str, Any] | None = None
    timeout: int | None = Field(None, ge=1, le=3600)
    max_retries: int | None = Field(None, ge=0, le=5)
    retry_delay: int | None = Field(None, ge=1, le=3600)
    retry_on_failure: bool | None = None
    claude_model: str | None = None
    required_env_vars: list[str] | None = None


class TaskResponse(TaskBase):
    """Schema for task response."""

    id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        """Pydantic config."""

        from_attributes = True


class TaskListResponse(BaseModel):
    """Schema for task list response."""

    tasks: list[TaskResponse]
    total: int
    page: int = 1
    page_size: int = 100


class TaskEnableRequest(BaseModel):
    """Schema for enabling/disabling a task."""

    enabled: bool = Field(..., description="Whether to enable or disable the task")
