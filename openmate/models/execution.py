"""Task execution model for tracking execution history."""

import enum
import uuid
from datetime import datetime
from typing import Any

import sqlalchemy
from sqlalchemy import JSON, DateTime, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from openmate.models.database import Base


class ExecutionStatus(str, enum.Enum):
    """Execution status enum."""

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    TIMEOUT = "timeout"
    CANCELLED = "cancelled"


class TaskExecution(Base):
    """
    Task execution record.

    Tracks each execution of a task including status, output, and errors.
    """

    __tablename__ = "task_executions"

    # Primary key
    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )

    # Foreign key
    task_id: Mapped[str] = mapped_column(String(50), sqlalchemy.ForeignKey("tasks.id"), index=True)

    # Status
    status: Mapped[ExecutionStatus] = mapped_column(
        sqlalchemy.Enum(ExecutionStatus), default=ExecutionStatus.PENDING, index=True
    )

    # Retry tracking
    attempt_number: Mapped[int] = mapped_column(sqlalchemy.Integer, default=1)

    # Claude session
    claude_session_id: Mapped[str | None] = mapped_column(String(100), nullable=True, index=True)

    # Timestamps
    scheduled_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    started_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    # Duration (calculated field, stored for performance)
    duration_seconds: Mapped[int | None] = mapped_column(sqlalchemy.Integer, nullable=True)

    # Claude API metrics
    duration_ms: Mapped[int | None] = mapped_column(sqlalchemy.Integer, nullable=True)
    duration_api_ms: Mapped[int | None] = mapped_column(sqlalchemy.Integer, nullable=True)
    num_turns: Mapped[int | None] = mapped_column(sqlalchemy.Integer, nullable=True)
    total_cost_usd: Mapped[float | None] = mapped_column(sqlalchemy.Float, nullable=True)

    # Token usage statistics (from usage field in response)
    usage_stats: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)

    # Request UUID
    request_uuid: Mapped[str | None] = mapped_column(String(100), nullable=True)

    # Output
    output_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    output_json: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)

    # Error handling
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Retry scheduling
    retry_scheduled_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    # Metadata
    created_at: Mapped[datetime] = mapped_column(
        sqlalchemy.DateTime, default=datetime.utcnow, index=True
    )

    def __repr__(self) -> str:
        return f"<TaskExecution(id={self.id}, task_id={self.task_id}, status={self.status.value})>"


class ExecutionLog(Base):
    """
    Execution log entries for streaming.

    Stores individual log lines for real-time streaming and recovery.
    """

    __tablename__ = "execution_logs"

    # Primary key
    id: Mapped[int] = mapped_column(sqlalchemy.BigInteger, primary_key=True, autoincrement=True)

    # Foreign key
    execution_id: Mapped[str] = mapped_column(
        String(36), sqlalchemy.ForeignKey("task_executions.id"), index=True
    )

    # Log entry
    log_line: Mapped[str] = mapped_column(Text, nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Stream type (stdout or stderr)
    stream_type: Mapped[str] = mapped_column(String(10), default="stdout")  # stdout, stderr

    # Sequence number for ordering
    sequence_number: Mapped[int] = mapped_column(sqlalchemy.Integer, default=0)

    def __repr__(self) -> str:
        return f"<ExecutionLog(id={self.id}, execution_id={self.execution_id}, seq={self.sequence_number})>"
