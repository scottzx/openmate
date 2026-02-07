"""Execution history API routes."""

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from openmate.api.deps import (
    get_execution_repository,
    get_scheduler,
    get_task_repository,
)
from openmate.api.schemas.executions import (
    ExecutionCreateRequest,
    ExecutionListResponse,
    ExecutionResponse,
    ResumeRequest,
)
from openmate.models.crud import ExecutionRepository, ExecutionStatus, TaskRepository
from openmate.models.execution import TaskExecution
from openmate.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter()


@router.get("/executions", response_model=ExecutionListResponse)
async def list_executions(
    task_id: str | None = Query(None, description="Filter by task ID"),
    status: ExecutionStatus | None = Query(None, description="Filter by status"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(100, ge=1, le=1000, description="Page size"),
    execution_repo: ExecutionRepository = Depends(get_execution_repository),
):
    """
    List executions.

    Args:
        task_id: Filter by task ID
        status: Filter by status
        page: Page number for pagination
        page_size: Number of items per page
        execution_repo: Execution repository

    Returns:
        List of executions
    """
    skip = (page - 1) * page_size
    executions = await execution_repo.list(
        task_id=task_id, status=status, skip=skip, limit=page_size
    )
    total = await execution_repo.count(task_id=task_id)

    return ExecutionListResponse(
        executions=[ExecutionResponse.model_validate(e) for e in executions],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/executions/{execution_id}", response_model=ExecutionResponse)
async def get_execution(
    execution_id: str,
    execution_repo: ExecutionRepository = Depends(get_execution_repository),
):
    """
    Get execution by ID.

    Args:
        execution_id: Execution ID
        execution_repo: Execution repository

    Returns:
        Execution details

    Raises:
        HTTPException: If execution not found
    """
    execution = await execution_repo.get(execution_id)

    if not execution:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Execution '{execution_id}' not found",
        )

    return ExecutionResponse.model_validate(execution)


@router.post("/executions/run", response_model=ExecutionResponse, status_code=status.HTTP_201_CREATED)
async def trigger_execution(
    request: ExecutionCreateRequest,
    task_repo: TaskRepository = Depends(get_task_repository),
    scheduler=Depends(get_scheduler),
):
    """
    Manually trigger a task execution.

    Args:
        request: Execution request
        task_repo: Task repository
        scheduler: Task scheduler

    Returns:
        Created execution

    Raises:
        HTTPException: If task not found or scheduler not available
    """
    # Verify task exists
    task = await task_repo.get_or_404(request.task_id)

    if not scheduler:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Scheduler not available",
        )

    # Trigger execution
    execution = await scheduler.trigger_task(request.task_id)

    logger.info(
        f"Triggered execution {execution.id} for task {request.task_id}",
        extra={"task_id": request.task_id, "execution_id": execution.id},
    )

    return ExecutionResponse.model_validate(execution)


@router.post("/executions/{execution_id}/resume", response_model=ExecutionResponse)
async def resume_execution(
    execution_id: str,
    request: ResumeRequest,
    execution_repo: ExecutionRepository = Depends(get_execution_repository),
    task_repo: TaskRepository = Depends(get_task_repository),
    scheduler=Depends(get_scheduler),
):
    """
    Resume or retry an execution.

    Args:
        execution_id: Execution ID
        request: Resume request
        execution_repo: Execution repository
        task_repo: Task repository
        scheduler: Task scheduler

    Returns:
        New execution

    Raises:
        HTTPException: If execution not found or scheduler not available
    """
    execution = await execution_repo.get(execution_id)

    if not execution:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Execution '{execution_id}' not found",
        )

    if not scheduler:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Scheduler not available",
        )

    # Get task
    task = await task_repo.get(execution.task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task '{execution.task_id}' not found",
        )

    # Handle different resume modes
    if request.mode == "continue":
        # Resume existing session
        # This would require async executor with --resume flag
        raise HTTPException(
            status_code=status.HTTP_501_NOT_IMPLEMENTED,
            detail="Continue mode not yet implemented",
        )

    elif request.mode == "retry":
        # Create new execution with same task
        new_execution = await scheduler.trigger_task(task.id)

    elif request.mode == "branch":
        # Create new execution with context from previous output
        # This would require modifying the prompt template
        raise HTTPException(
            status_code=status.HTTP_501_NOT_IMPLEMENTED,
            detail="Branch mode not yet implemented",
        )

    logger.info(
        f"Resumed execution {execution_id} with mode {request.mode.value}",
        extra={"execution_id": execution_id, "mode": request.mode.value},
    )

    return ExecutionResponse.model_validate(new_execution)


@router.delete("/executions/{execution_id}", status_code=status.HTTP_204_NO_CONTENT)
async def cancel_execution(
    execution_id: str,
    execution_repo: ExecutionRepository = Depends(get_execution_repository),
):
    """
    Cancel a running execution.

    Args:
        execution_id: Execution ID
        execution_repo: Execution repository

    Raises:
        HTTPException: If execution not found or not running
    """
    execution = await execution_repo.get(execution_id)

    if not execution:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Execution '{execution_id}' not found",
        )

    if execution.status != ExecutionStatus.RUNNING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Execution '{execution_id}' is not running",
        )

    # Cancel execution
    # Note: This requires async executor with subprocess management
    await execution_repo.update_status(execution_id, ExecutionStatus.CANCELLED)

    logger.info(f"Cancelled execution {execution_id}", extra={"execution_id": execution_id})
