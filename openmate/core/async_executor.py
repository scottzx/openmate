"""Async Claude CLI executor with real-time streaming."""

import asyncio
import json
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Any

import jsonschema

from openmate.models.execution import ExecutionStatus, TaskExecution
from openmate.models.task import Task
from openmate.utils.exceptions import ExecutionTimeoutError
from openmate.utils.logger import get_logger

logger = get_logger(__name__)


class AsyncClaudeExecutor:
    """Execute Claude CLI prompts with async streaming."""

    def __init__(
        self,
        mcp_config_path: Path | None = None,
        ws_manager=None,
        db_session_factory=None,
    ):
        """
        Initialize async executor.

        Args:
            mcp_config_path: Path to MCP server configuration
            ws_manager: WebSocket manager for streaming logs
            db_session_factory: Factory for creating database sessions
        """
        self.mcp_config_path = mcp_config_path
        self.ws_manager = ws_manager
        self.db_session_factory = db_session_factory

    async def execute(
        self,
        task: Task,
        execution: TaskExecution,
        env_vars: dict[str, str] | None = None,
        resume_session_id: str | None = None,
    ) -> TaskExecution:
        """
        Execute a task using Claude CLI with streaming.

        Args:
            task: Task to execute
            execution: Execution record to update
            env_vars: Environment variables to pass to subprocess
            resume_session_id: Optional Claude session ID to resume

        Returns:
            Updated execution record

        Raises:
            ExecutionTimeoutError: If execution times out
        """
        from openmate.models.crud import ExecutionRepository

        execution_repo = ExecutionRepository

        # Build command
        cmd = self._build_command(task, resume_session_id)

        # Prepare environment
        env = self._prepare_environment(env_vars, task.required_env_vars)

        logger.info(
            f"Executing task {task.id}",
            extra={"task_id": task.id, "execution_id": execution.id},
        )

        try:
            # Create subprocess
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                env=env,
            )

            # Write prompt to stdin
            prompt = self._get_prompt(task)
            process.stdin.write(prompt.encode())
            await process.stdin.drain()
            process.stdin.close()

            # Update status to running
            execution.status = ExecutionStatus.RUNNING
            execution.started_at = datetime.utcnow()

            # Stream output
            output_lines = []
            error_lines = []

            async def stream_stdout():
                """Stream stdout line by line."""
                while True:
                    line = await process.stdout.readline()
                    if not line:
                        break

                    line_text = line.decode("utf-8", errors="replace")
                    output_lines.append(line_text)

                    # Persist to database
                    if self.db_session_factory:
                        async with self.db_session_factory() as session:
                            repo = ExecutionRepository(session)
                            await repo.append_log(execution.id, line_text, "stdout")

                    # Broadcast via WebSocket
                    if self.ws_manager:
                        await self.ws_manager.send_log(execution.id, line_text)

            async def stream_stderr():
                """Stream stderr line by line."""
                while True:
                    line = await process.stderr.readline()
                    if not line:
                        break

                    line_text = line.decode("utf-8", errors="replace")
                    error_lines.append(line_text)

                    # Broadcast via WebSocket
                    if self.ws_manager:
                        await self.ws_manager.send_log(execution.id, line_text, stream_type="stderr")

            # Run both streams concurrently
            await asyncio.gather(stream_stdout(), stream_stderr())

            # Wait for process to complete with timeout
            try:
                returncode = await asyncio.wait_for(process.wait(), timeout=task.timeout)
            except asyncio.TimeoutError:
                # Kill process group
                try:
                    os.killpg(os.getpgid(process.pid), 9)  # SIGKILL
                except (ProcessLookupError, OSError):
                    pass

                execution.status = ExecutionStatus.TIMEOUT
                execution.error_message = f"Execution timed out after {task.timeout} seconds"
                execution.completed_at = datetime.utcnow()
                logger.warning(
                    f"Task {task.id} timed out",
                    extra={"task_id": task.id, "execution_id": execution.id},
                )
                raise ExecutionTimeoutError(f"Task {task.id} timed out")

            # Handle return code
            if returncode != 0:
                execution.status = ExecutionStatus.FAILED
                execution.error_message = "\n".join(error_lines) or "Unknown error"
                execution.output_text = "".join(output_lines)
                execution.completed_at = datetime.utcnow()
                logger.error(
                    f"Task {task.id} failed with code {returncode}",
                    extra={"task_id": task.id, "execution_id": execution.id},
                )
                return execution

            # Extract session ID from stderr
            session_id = self._extract_session_id("\n".join(error_lines))
            execution.claude_session_id = session_id

            # Parse output
            output_text = "".join(output_lines)

            if task.output_format == "json":
                try:
                    output_json = json.loads(output_text)

                    # Validate against schema if provided
                    if task.json_schema:
                        jsonschema.validate(instance=output_json, schema=task.json_schema)

                    execution.output_json = output_json
                    execution.output_text = output_text
                except json.JSONDecodeError as e:
                    execution.status = ExecutionStatus.FAILED
                    execution.error_message = f"Invalid JSON output: {e}"
                    execution.output_text = output_text
                    logger.error(
                        f"Task {task.id} produced invalid JSON: {e}",
                        extra={"task_id": task.id, "execution_id": execution.id},
                    )
                    return execution
            else:
                execution.output_text = output_text

            # Success
            execution.status = ExecutionStatus.COMPLETED
            execution.completed_at = datetime.utcnow()
            if execution.started_at:
                execution.duration_seconds = int(
                    (execution.completed_at - execution.started_at).total_seconds()
                )

            logger.info(
                f"Task {task.id} completed successfully",
                extra={"task_id": task.id, "execution_id": execution.id, "session_id": session_id},
            )

        except Exception as e:
            execution.status = ExecutionStatus.FAILED
            execution.error_message = str(e)
            execution.completed_at = datetime.utcnow()
            logger.error(
                f"Task {task.id} failed with exception: {e}",
                extra={"task_id": task.id, "execution_id": execution.id},
                exc_info=True,
            )

        return execution

    def _build_command(
        self, task: Task, resume_session_id: str | None = None
    ) -> list[str]:
        """
        Build Claude CLI command.

        Args:
            task: Task to execute
            resume_session_id: Optional session ID to resume

        Returns:
            Command as list of strings
        """
        cmd = ["claude", "-p"]

        # Output format
        if task.output_format == "json":
            cmd.extend(["--output-format", "json"])

        # MCP config
        if self.mcp_config_path:
            cmd.extend(["--mcp-config", str(self.mcp_config_path)])

        # Resume session
        if resume_session_id:
            cmd.extend(["--resume", resume_session_id])

        return cmd

    def _prepare_environment(
        self,
        custom_vars: dict[str, str] | None,
        required_vars: list[str],
    ) -> dict[str, str]:
        """
        Prepare environment variables for subprocess.

        Args:
            custom_vars: Custom environment variables
            required_vars: Required environment variable names

        Returns:
            Environment dictionary
        """
        env = os.environ.copy()

        # Add custom variables
        if custom_vars:
            env.update(custom_vars)

        # Check required variables
        missing = [var for var in required_vars if var not in env]
        if missing:
            raise ValueError(f"Missing required environment variables: {', '.join(missing)}")

        return env

    def _get_prompt(self, task: Task) -> str:
        """
        Get full prompt for task.

        Args:
            task: Task definition

        Returns:
            Complete prompt string
        """
        prompt_parts = []

        if task.system_prompt:
            prompt_parts.append(f"System: {task.system_prompt}")

        if task.user_prompt_template:
            prompt_parts.append(f"User: {task.user_prompt_template}")

        return "\n\n".join(prompt_parts) if prompt_parts else "Hello"

    def _extract_session_id(self, stderr: str) -> str | None:
        """
        Extract Claude session ID from stderr.

        Args:
            stderr: Standard error output

        Returns:
            Session ID or None
        """
        patterns = [
            r"Session ID: ([a-zA-Z0-9_-]+)",
            r"session[_-]?id[:\s]+([a-zA-Z0-9_-]+)",
            r"([a-zA-Z0-9]{20,})",
        ]

        for pattern in patterns:
            match = re.search(pattern, stderr, re.IGNORECASE)
            if match:
                return match.group(1)

        return None
