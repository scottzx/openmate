"""Claude CLI executor for running tasks."""

import json
import subprocess
from pathlib import Path
from typing import Any

import jsonschema

from openmate.models.execution import ExecutionStatus, TaskExecution
from openmate.models.task import Task
from openmate.utils.exceptions import CLIError, ExecutionTimeoutError
from openmate.utils.logger import get_logger

logger = get_logger(__name__)


class ClaudeExecutor:
    """Execute Claude CLI prompts."""

    def __init__(self, mcp_config_path: Path | None = None):
        """
        Initialize executor.

        Args:
            mcp_config_path: Path to MCP server configuration
        """
        self.mcp_config_path = mcp_config_path

    def execute(
        self,
        task: Task,
        execution: TaskExecution,
        env_vars: dict[str, str] | None = None,
        resume_session_id: str | None = None,
    ) -> TaskExecution:
        """
        Execute a task using Claude CLI.

        Args:
            task: Task to execute
            execution: Execution record to update
            env_vars: Environment variables to pass to subprocess
            resume_session_id: Optional Claude session ID to resume

        Returns:
            Updated execution record

        Raises:
            ExecutionTimeoutError: If execution times out
            CLIError: If CLI execution fails
        """
        # Build command
        cmd = self._build_command(task, resume_session_id)

        # Prepare environment
        env = self._prepare_environment(env_vars, task.required_env_vars)

        logger.info(
            f"Executing task {task.id}",
            extra={"task_id": task.id, "execution_id": execution.id},
        )

        # Get the prompt
        prompt = self.get_prompt(task)

        try:
            # Run subprocess with prompt as input
            result = subprocess.run(
                cmd,
                input=prompt,  # Pass prompt via stdin
                capture_output=True,
                text=True,
                timeout=task.timeout,
                env=env,
                check=False,
            )

            # Parse output based on format
            if task.output_format == "json":
                try:
                    output_json = json.loads(result.stdout)

                    # Validate against schema if provided
                    if task.json_schema:
                        jsonschema.validate(instance=output_json, schema=task.json_schema)

                    # Extract session ID from JSON response
                    session_id = output_json.get("session_id")
                    execution.claude_session_id = session_id

                    # Store full JSON response
                    execution.output_json = output_json

                    # Extract result text for output_text
                    execution.output_text = output_json.get("result", result.stdout)

                    # Extract Claude API metrics
                    execution.duration_ms = output_json.get("duration_ms")
                    execution.duration_api_ms = output_json.get("duration_api_ms")
                    execution.num_turns = output_json.get("num_turns")
                    execution.total_cost_usd = output_json.get("total_cost_usd")
                    execution.usage_stats = output_json.get("usage")
                    execution.request_uuid = output_json.get("uuid")

                except json.JSONDecodeError as e:
                    execution.status = ExecutionStatus.FAILED
                    execution.error_message = f"Invalid JSON output: {e}"
                    execution.output_text = result.stdout
                    logger.error(
                        f"Task {task.id} produced invalid JSON: {e}",
                        extra={"task_id": task.id, "execution_id": execution.id},
                    )
                    return execution
            else:
                # Text output - extract session ID from stderr
                output_text = result.stdout
                session_id = self._extract_session_id(result.stderr)
                execution.claude_session_id = session_id
                execution.output_text = output_text

            if result.returncode != 0:
                # Execution failed
                error_msg = result.stderr or "Unknown error"
                execution.status = ExecutionStatus.FAILED
                execution.error_message = error_msg
                logger.error(
                    f"Task {task.id} failed with code {result.returncode}: {error_msg}",
                    extra={"task_id": task.id, "execution_id": execution.id},
                )
                return execution

            # Success
            execution.status = ExecutionStatus.COMPLETED
            logger.info(
                f"Task {task.id} completed successfully",
                extra={"task_id": task.id, "execution_id": execution.id, "session_id": session_id},
            )

        except subprocess.TimeoutExpired as e:
            execution.status = ExecutionStatus.TIMEOUT
            execution.error_message = f"Execution timed out after {task.timeout} seconds"
            execution.output_text = e.stdout if e.stdout else None
            logger.warning(
                f"Task {task.id} timed out",
                extra={"task_id": task.id, "execution_id": execution.id},
            )
            raise ExecutionTimeoutError(f"Task {task.id} timed out") from e

        except Exception as e:
            execution.status = ExecutionStatus.FAILED
            execution.error_message = str(e)
            logger.error(
                f"Task {task.id} failed with exception: {e}",
                extra={"task_id": task.id, "execution_id": execution.id},
                exc_info=True,
            )
            raise CLIError(f"Execution failed: {e}") from e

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
        cmd = [
            "claude",
            "-p",  # Use prompt from stdin
            "--dangerously-skip-permissions",  # Bypass permission checks for automated execution
        ]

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

        Raises:
            CLIError: If required environment variables are missing
        """
        import os

        env = os.environ.copy()

        # Add custom variables
        if custom_vars:
            env.update(custom_vars)

        # Check required variables
        missing = [var for var in required_vars if var not in env]
        if missing:
            raise CLIError(f"Missing required environment variables: {', '.join(missing)}")

        return env

    def _extract_session_id(self, stderr: str) -> str | None:
        """
        Extract Claude session ID from stderr.

        Args:
            stderr: Standard error output

        Returns:
            Session ID or None
        """
        # Session ID pattern in Claude CLI stderr
        import re

        # Look for patterns like "Session ID: xxx" or similar
        patterns = [
            r"Session ID: ([a-zA-Z0-9_-]+)",
            r"session[_-]?id[:\s]+([a-zA-Z0-9_-]+)",
            r"([a-zA-Z0-9]{20,})",  # Long alphanumeric string
        ]

        for pattern in patterns:
            match = re.search(pattern, stderr, re.IGNORECASE)
            if match:
                return match.group(1)

        return None

    def get_prompt(self, task: Task) -> str:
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
