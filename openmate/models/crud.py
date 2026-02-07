"""CRUD operations using repository pattern."""

from __future__ import annotations

from typing import Any

import sqlalchemy
from sqlalchemy import Select, desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from openmate.models.execution import ExecutionLog, ExecutionStatus, TaskExecution
from openmate.models.task import Task
from openmate.utils.exceptions import TaskNotFoundError


class TaskRepository:
    """Repository for Task CRUD operations."""

    def __init__(self, session: AsyncSession) -> None:
        """
        Initialize repository.

        Args:
            session: Database session
        """
        self.session = session

    async def create(self, task_data: dict[str, Any]) -> Task:
        """
        Create a new task.

        Args:
            task_data: Task data

        Returns:
            Created task
        """
        task = Task(**task_data)
        self.session.add(task)
        await self.session.commit()
        await self.session.refresh(task)
        return task

    async def get(self, task_id: str) -> Task | None:
        """
        Get task by ID.

        Args:
            task_id: Task ID

        Returns:
            Task or None if not found
        """
        result = await self.session.execute(select(Task).where(Task.id == task_id))
        return result.scalar_one_or_none()

    async def get_or_404(self, task_id: str) -> Task:
        """
        Get task by ID or raise exception.

        Args:
            task_id: Task ID

        Returns:
            Task

        Raises:
            TaskNotFoundError: If task not found
        """
        task = await self.get(task_id)
        if not task:
            raise TaskNotFoundError(task_id)
        return task

    async def list(
        self,
        enabled_only: bool = False,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Task]:
        """
        List tasks.

        Args:
            enabled_only: Only return enabled tasks
            skip: Number of tasks to skip
            limit: Maximum number of tasks to return

        Returns:
            List of tasks
        """
        query = select(Task)

        if enabled_only:
            query = query.where(Task.enabled == True)

        query = query.offset(skip).limit(limit).order_by(Task.created_at)

        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def update(self, task_id: str, updates: dict[str, Any]) -> Task | None:
        """
        Update task.

        Args:
            task_id: Task ID
            updates: Fields to update

        Returns:
            Updated task or None if not found
        """
        task = await self.get(task_id)
        if not task:
            return None

        for field, value in updates.items():
            if hasattr(task, field):
                setattr(task, field, value)

        await self.session.commit()
        await self.session.refresh(task)
        return task

    async def delete(self, task_id: str) -> bool:
        """
        Delete task.

        Args:
            task_id: Task ID

        Returns:
            True if deleted, False if not found
        """
        task = await self.get(task_id)
        if not task:
            return False

        await self.session.delete(task)
        await self.session.commit()
        return True

    async def count(self, enabled_only: bool = False) -> int:
        """
        Count tasks.

        Args:
            enabled_only: Only count enabled tasks

        Returns:
            Number of tasks
        """
        from sqlalchemy import func

        query = select(func.count(Task.id))
        if enabled_only:
            query = query.where(Task.enabled == True)

        result = await self.session.execute(query)
        return result.scalar()


class ExecutionRepository:
    """Repository for TaskExecution CRUD operations."""

    def __init__(self, session: AsyncSession) -> None:
        """
        Initialize repository.

        Args:
            session: Database session
        """
        self.session = session

    async def create(self, execution_data: dict[str, Any]) -> TaskExecution:
        """
        Create a new execution.

        Args:
            execution_data: Execution data

        Returns:
            Created execution
        """
        execution = TaskExecution(**execution_data)
        self.session.add(execution)
        await self.session.commit()
        await self.session.refresh(execution)
        return execution

    async def get(self, execution_id: str) -> TaskExecution | None:
        """
        Get execution by ID.

        Args:
            execution_id: Execution ID

        Returns:
            Execution or None if not found
        """
        result = await self.session.execute(
            select(TaskExecution).where(TaskExecution.id == execution_id)
        )
        return result.scalar_one_or_none()

    async def list(
        self,
        task_id: str | None = None,
        status: ExecutionStatus | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[TaskExecution]:
        """
        List executions.

        Args:
            task_id: Filter by task ID
            status: Filter by status
            skip: Number of executions to skip
            limit: Maximum number of executions to return

        Returns:
            List of executions
        """
        query = select(TaskExecution)

        if task_id:
            query = query.where(TaskExecution.task_id == task_id)

        if status:
            query = query.where(TaskExecution.status == status)

        query = query.offset(skip).limit(limit).order_by(desc(TaskExecution.created_at))

        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def update(
        self, execution_id: str, updates: dict[str, Any]
    ) -> TaskExecution | None:
        """
        Update execution.

        Args:
            execution_id: Execution ID
            updates: Fields to update

        Returns:
            Updated execution or None if not found
        """
        execution = await self.get(execution_id)
        if not execution:
            return None

        for field, value in updates.items():
            if hasattr(execution, field):
                setattr(execution, field, value)

        await self.session.commit()
        await self.session.refresh(execution)
        return execution

    async def update_status(
        self, execution_id: str, status: ExecutionStatus
    ) -> TaskExecution | None:
        """
        Update execution status.

        Args:
            execution_id: Execution ID
            status: New status

        Returns:
            Updated execution or None if not found
        """
        from datetime import datetime

        updates = {"status": status}

        # Set timestamps based on status
        if status == ExecutionStatus.RUNNING and not updates.get("started_at"):
            updates["started_at"] = datetime.utcnow()

        if status in (
            ExecutionStatus.COMPLETED,
            ExecutionStatus.FAILED,
            ExecutionStatus.TIMEOUT,
            ExecutionStatus.CANCELLED,
        ):
            updates["completed_at"] = datetime.utcnow()

        return await self.update(execution_id, updates)

    async def append_log(
        self, execution_id: str, log_line: str, stream_type: str = "stdout"
    ) -> ExecutionLog:
        """
        Append log line to execution.

        Args:
            execution_id: Execution ID
            log_line: Log line to append
            stream_type: Stream type (stdout or stderr)

        Returns:
            Created log entry
        """
        # Get current sequence number
        from sqlalchemy import func

        result = await self.session.execute(
            select(func.max(ExecutionLog.sequence_number)).where(
                ExecutionLog.execution_id == execution_id
            )
        )
        max_seq = result.scalar() or 0

        log = ExecutionLog(
            execution_id=execution_id,
            log_line=log_line,
            stream_type=stream_type,
            sequence_number=max_seq + 1,
        )
        self.session.add(log)
        await self.session.commit()
        return log

    async def get_logs(
        self, execution_id: str, skip: int = 0, limit: int = 1000
    ) -> list[ExecutionLog]:
        """
        Get logs for execution.

        Args:
            execution_id: Execution ID
            skip: Number of logs to skip
            limit: Maximum number of logs to return

        Returns:
            List of log entries
        """
        query = select(ExecutionLog).where(ExecutionLog.execution_id == execution_id)
        query = query.order_by(ExecutionLog.sequence_number).offset(skip).limit(limit)

        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def count(self, task_id: str | None = None) -> int:
        """
        Count executions.

        Args:
            task_id: Filter by task ID

        Returns:
            Number of executions
        """
        from sqlalchemy import func

        query = select(func.count(TaskExecution.id))

        if task_id:
            query = query.where(TaskExecution.task_id == task_id)

        result = await self.session.execute(query)
        return result.scalar()
