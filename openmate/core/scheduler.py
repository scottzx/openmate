"""Task scheduler using APScheduler."""

import asyncio
from datetime import datetime
from pathlib import Path
from typing import Callable

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from sqlalchemy.ext.asyncio import AsyncSession

from openmate.core.executor import ClaudeExecutor
from openmate.core.mcp_manager import MCPManager
from openmate.models.crud import ExecutionRepository, TaskRepository
from openmate.models.execution import ExecutionStatus, TaskExecution
from openmate.models.task import Task
from openmate.utils.exceptions import SchedulerError
from openmate.utils.logger import get_logger

logger = get_logger(__name__)


class TaskScheduler:
    """Schedule and execute tasks using APScheduler."""

    def __init__(
        self,
        db_session_factory: Callable[[], AsyncSession],
        mcp_config_path: str | None = None,
        max_concurrent: int = 3,
    ):
        """
        Initialize task scheduler.

        Args:
            db_session_factory: Factory function for creating database sessions
            mcp_config_path: Path to MCP configuration
            max_concurrent: Maximum concurrent executions
        """
        self.db_session_factory = db_session_factory
        self.mcp_manager = MCPManager()
        self.executor = ClaudeExecutor(
            mcp_config_path=Path(mcp_config_path) if mcp_config_path else None
        )
        self.max_concurrent = max_concurrent

        # Create scheduler
        self.scheduler = BackgroundScheduler()

        # Track running jobs
        self._running_jobs: dict[str, any] = {}

    async def start(self) -> None:
        """Start the scheduler."""
        try:
            # Load all enabled tasks and schedule them
            await self.reload_tasks()

            # Start APScheduler
            self.scheduler.start()
            logger.info("Task scheduler started")
        except Exception as e:
            raise SchedulerError(f"Failed to start scheduler: {e}") from e

    async def stop(self) -> None:
        """Stop the scheduler."""
        try:
            # Wait for running jobs to complete
            if self._running_jobs:
                logger.info(f"Waiting for {len(self._running_jobs)} running jobs to complete")
                await asyncio.sleep(2)

            self.scheduler.shutdown(wait=True)
            logger.info("Task scheduler stopped")
        except Exception as e:
            raise SchedulerError(f"Failed to stop scheduler: {e}") from e

    async def reload_tasks(self) -> None:
        """Reload all tasks from database and reschedule."""
        async with self.db_session_factory() as session:
            task_repo = TaskRepository(session)
            tasks = await task_repo.list(enabled_only=True)

        # Remove existing jobs
        existing_jobs = {job.id for job in self.scheduler.get_jobs()}
        task_ids = {task.id for task in tasks}

        # Remove jobs that no longer exist
        jobs_to_remove = existing_jobs - task_ids
        for job_id in jobs_to_remove:
            self.scheduler.remove_job(job_id)
            logger.debug(f"Removed job for task {job_id}")

        # Add or update jobs
        for task in tasks:
            if task.id not in existing_jobs:
                # New job
                self._schedule_task(task)
                logger.info(f"Scheduled task {task.id} ({task.schedule_type})")
            else:
                # Update existing job
                self.scheduler.reschedule_job(
                    task.id, trigger=self._build_trigger(task)
                )
                logger.debug(f"Rescheduled task {task.id}")

        logger.info(f"Reloaded {len(tasks)} tasks")

    def _schedule_task(self, task: Task) -> None:
        """
        Schedule a task.

        Args:
            task: Task to schedule
        """
        trigger = self._build_trigger(task)

        self.scheduler.add_job(
            self._execute_task_wrapper,
            trigger=trigger,
            id=task.id,
            args=[task.id],
            name=task.name,
        )

    def _build_trigger(self, task: Task) -> CronTrigger | IntervalTrigger | None:
        """
        Build APScheduler trigger from task.

        Args:
            task: Task definition

        Returns:
            Trigger object or None
        """
        if task.schedule_type == "cron":
            # Parse cron expression
            # Expected format: "minute hour day month day_of_week"
            parts = task.schedule_expression.split()
            if len(parts) != 5:
                logger.warning(f"Invalid cron expression for task {task.id}")
                return None

            return CronTrigger(
                minute=parts[0],
                hour=parts[1],
                day=parts[2],
                month=parts[3],
                day_of_week=parts[4],
            )

        elif task.schedule_type == "interval":
            # Parse interval expression
            # Expected format: "X seconds/minutes/hours"
            parts = task.schedule_expression.split()
            if len(parts) != 2:
                logger.warning(f"Invalid interval expression for task {task.id}")
                return None

            value = int(parts[0])
            unit = parts[1].lower()

            if unit.startswith("second"):
                return IntervalTrigger(seconds=value)
            elif unit.startswith("minute"):
                return IntervalTrigger(minutes=value)
            elif unit.startswith("hour"):
                return IntervalTrigger(hours=value)
            else:
                logger.warning(f"Unknown interval unit for task {task.id}")
                return None

        return None

    async def trigger_task(self, task_id: str) -> TaskExecution:
        """
        Manually trigger a task execution.

        Args:
            task_id: Task ID to execute

        Returns:
            Created execution record

        Raises:
            SchedulerError: If task not found or execution fails
        """
        async with self.db_session_factory() as session:
            task_repo = TaskRepository(session)
            task = await task_repo.get_or_404(task_id)

        # Create execution record
        execution = await self._create_execution(task)

        # Execute task
        await self._execute_task(task, execution)

        return execution

    def _execute_task_wrapper(self, task_id: str) -> None:
        """
        Wrapper for executing task in scheduler context.

        APScheduler runs this in a thread pool executor, which doesn't have
        an event loop. We use asyncio.run() to create a new event loop for
        each task execution.

        Args:
            task_id: Task ID to execute
        """
        asyncio.run(self._execute_task_wrapper_async(task_id))

    async def _execute_task_wrapper_async(self, task_id: str) -> None:
        """
        Async wrapper for executing task.

        Args:
            task_id: Task ID to execute
        """
        async with self.db_session_factory() as session:
            task_repo = TaskRepository(session)
            task = await task_repo.get_or_404(task_id)

        # Create and execute
        execution = await self._create_execution(task)
        await self._execute_task(task, execution)

    async def _create_execution(self, task: Task) -> TaskExecution:
        """
        Create execution record.

        Args:
            task: Task to create execution for

        Returns:
            Created execution
        """
        async with self.db_session_factory() as session:
            execution_repo = ExecutionRepository(session)

            execution_data = {
                "task_id": task.id,
                "status": ExecutionStatus.PENDING,
                "scheduled_at": datetime.utcnow(),
                "attempt_number": 1,
            }

            execution = await execution_repo.create(execution_data)

        return execution

    async def _execute_task(self, task: Task, execution: TaskExecution) -> TaskExecution:
        """
        Execute a task.

        Args:
            task: Task to execute
            execution: Execution record to update

        Returns:
            Updated execution record
        """
        async with self.db_session_factory() as session:
            execution_repo = ExecutionRepository(session)

            # Update status to running
            execution = await execution_repo.update_status(execution.id, ExecutionStatus.RUNNING)

        try:
            # Get prompt from task
            prompt = self.executor.get_prompt(task)

            # Execute with Claude CLI
            # Note: In sync mode, we need to run the async executor
            # For now, using sync executor
            execution = self.executor.execute(task, execution)

            # Save results
            async with self.db_session_factory() as session:
                execution_repo = ExecutionRepository(session)
                execution = await execution_repo.update(
                    execution.id,
                    {
                        "status": execution.status,
                        "output_text": execution.output_text,
                        "output_json": execution.output_json,
                        "error_message": execution.error_message,
                        "claude_session_id": execution.claude_session_id,
                        "started_at": execution.started_at,
                        "completed_at": execution.completed_at,
                        "duration_seconds": execution.duration_seconds,
                        # Claude API metrics
                        "duration_ms": execution.duration_ms,
                        "duration_api_ms": execution.duration_api_ms,
                        "num_turns": execution.num_turns,
                        "total_cost_usd": execution.total_cost_usd,
                        "usage_stats": execution.usage_stats,
                        "request_uuid": execution.request_uuid,
                    },
                )

            # Handle retries if needed
            if (
                execution.status == ExecutionStatus.FAILED
                and task.retry_on_failure
                and execution.attempt_number < task.max_retries
            ):
                await self._schedule_retry(task, execution)

        except Exception as e:
            logger.error(f"Task execution failed: {e}", exc_info=True)
            async with self.db_session_factory() as session:
                execution_repo = ExecutionRepository(session)
                await execution_repo.update(
                    execution.id,
                    {
                        "status": ExecutionStatus.FAILED,
                        "error_message": str(e),
                        "completed_at": datetime.utcnow(),
                    },
                )

        return execution

    async def _schedule_retry(self, task: Task, execution: TaskExecution) -> None:
        """
        Schedule retry for failed execution.

        Args:
            task: Task definition
            execution: Failed execution
        """
        from datetime import timedelta

        retry_at = datetime.utcnow() + timedelta(seconds=task.retry_delay)

        async with self.db_session_factory() as session:
            execution_repo = ExecutionRepository(session)
            await execution_repo.update(execution.id, {"retry_scheduled_at": retry_at})

        # Schedule retry job
        self.scheduler.add_job(
            self._execute_task_wrapper,
            "date",
            run_date=retry_at,
            id=f"{execution.id}_retry",
            args=[task.id],
        )

        logger.info(
            f"Scheduled retry for task {task.id} at {retry_at}",
            extra={"task_id": task.id, "execution_id": execution.id},
        )
