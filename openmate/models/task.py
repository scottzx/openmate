"""Task model for storing task definitions."""

from datetime import datetime
from typing import Any

import sqlalchemy
from sqlalchemy import JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from openmate.models.database import Base


class Task(Base):
    """
    Task definition.

    Represents a schedulable task that executes Claude prompts.
    """

    __tablename__ = "tasks"

    # Primary key
    id: Mapped[str] = mapped_column(String(50), primary_key=True)

    # Basic info
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="")
    enabled: Mapped[bool] = mapped_column(sqlalchemy.Boolean, default=True, index=True)

    # Schedule
    schedule_type: Mapped[str] = mapped_column(
        String(20), nullable=False, default="none"
    )  # cron, interval, none
    schedule_expression: Mapped[str] = mapped_column(String(200), default="")

    # Prompts
    system_prompt: Mapped[str] = mapped_column(Text, default="")
    user_prompt_template: Mapped[str] = mapped_column(Text, default="")

    # Output configuration
    output_format: Mapped[str] = mapped_column(String(20), default="text")  # text, json
    json_schema: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)

    # Execution settings
    timeout: Mapped[int] = mapped_column(sqlalchemy.Integer, default=300)
    max_retries: Mapped[int] = mapped_column(sqlalchemy.Integer, default=0)
    retry_delay: Mapped[int] = mapped_column(sqlalchemy.Integer, default=60)
    retry_on_failure: Mapped[bool] = mapped_column(sqlalchemy.Boolean, default=False)

    # Claude configuration
    claude_model: Mapped[str] = mapped_column(String(50), default="sonnet")

    # Environment
    required_env_vars: Mapped[list[str]] = mapped_column(JSON, default=list)

    # Metadata
    created_at: Mapped[datetime] = mapped_column(
        sqlalchemy.DateTime, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        sqlalchemy.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    def __repr__(self) -> str:
        return f"<Task(id={self.id}, name={self.name}, enabled={self.enabled})>"
