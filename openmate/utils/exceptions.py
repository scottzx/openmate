"""Custom exception classes for OpenMate."""


class OpenMateError(Exception):
    """Base exception for OpenMate."""

    pass


class ConfigurationError(OpenMateError):
    """Raised when configuration is invalid or missing."""

    pass


class DatabaseError(OpenMateError):
    """Raised when database operation fails."""

    pass


class TaskNotFoundError(OpenMateError):
    """Raised when a task doesn't exist."""

    def __init__(self, task_id: str):
        self.task_id = task_id
        super().__init__(f"Task not found: {task_id}")


class TaskValidationError(OpenMateError):
    """Raised when task validation fails."""

    pass


class ExecutionError(OpenMateError):
    """Raised when task execution fails."""

    pass


class ExecutionNotFoundError(OpenMateError):
    """Raised when an execution doesn't exist."""

    def __init__(self, execution_id: str):
        self.execution_id = execution_id
        super().__init__(f"Execution not found: {execution_id}")


class ExecutionTimeoutError(ExecutionError):
    """Raised when execution times out."""

    pass


class SchedulerError(OpenMateError):
    """Raised when scheduler operation fails."""

    pass


class CLIError(OpenMateError):
    """Raised when Claude CLI operation fails."""

    pass
