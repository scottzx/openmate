"""Task management API routes."""

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from openmate.api.deps import get_scheduler, get_task_repository
from openmate.api.schemas.tasks import (
    TaskCreate,
    TaskEnableRequest,
    TaskListResponse,
    TaskResponse,
    TaskUpdate,
)
from openmate.models.crud import TaskRepository
from openmate.models.task import Task
from openmate.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter()


@router.get("/tasks", response_model=TaskListResponse)
async def list_tasks(
    enabled_only: bool = Query(False, description="Only return enabled tasks"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(100, ge=1, le=1000, description="Page size"),
    task_repo: TaskRepository = Depends(get_task_repository),
):
    """
    List all tasks.

    Args:
        enabled_only: Filter by enabled status
        page: Page number for pagination
        page_size: Number of items per page
        task_repo: Task repository

    Returns:
        List of tasks
    """
    skip = (page - 1) * page_size
    tasks = await task_repo.list(enabled_only=enabled_only, skip=skip, limit=page_size)
    total = await task_repo.count(enabled_only=enabled_only)

    return TaskListResponse(
        tasks=[TaskResponse.model_validate(task) for task in tasks],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/tasks/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: str,
    task_repo: TaskRepository = Depends(get_task_repository),
):
    """
    Get task by ID.

    Args:
        task_id: Task ID
        task_repo: Task repository

    Returns:
        Task details

    Raises:
        HTTPException: If task not found
    """
    task = await task_repo.get_or_404(task_id)
    return TaskResponse.model_validate(task)


@router.post("/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    task_data: TaskCreate,
    task_repo: TaskRepository = Depends(get_task_repository),
    scheduler=Depends(get_scheduler),
):
    """
    Create a new task.

    Args:
        task_data: Task data
        task_repo: Task repository
        scheduler: Task scheduler

    Returns:
        Created task
    """
    # Check if task already exists
    existing = await task_repo.get(task_data.id)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Task with ID '{task_data.id}' already exists",
        )

    # Create task
    task = await task_repo.create(task_data.model_dump())

    # Reload scheduler if task is enabled
    if task.enabled and scheduler:
        await scheduler.reload_tasks()

    logger.info(f"Created task {task.id}", extra={"task_id": task.id})

    return TaskResponse.model_validate(task)


@router.put("/tasks/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: str,
    task_updates: TaskUpdate,
    task_repo: TaskRepository = Depends(get_task_repository),
    scheduler=Depends(get_scheduler),
):
    """
    Update a task.

    Args:
        task_id: Task ID
        task_updates: Fields to update
        task_repo: Task repository
        scheduler: Task scheduler

    Returns:
        Updated task

    Raises:
        HTTPException: If task not found
    """
    task = await task_repo.get_or_404(task_id)

    # Get update dict (only set fields)
    update_dict = task_updates.model_dump(exclude_unset=True)

    # Update task
    updated_task = await task_repo.update(task_id, update_dict)

    if not updated_task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task '{task_id}' not found",
        )

    # Reload scheduler to pick up changes
    if scheduler:
        await scheduler.reload_tasks()

    logger.info(f"Updated task {task_id}", extra={"task_id": task_id})

    return TaskResponse.model_validate(updated_task)


@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    task_id: str,
    task_repo: TaskRepository = Depends(get_task_repository),
    scheduler=Depends(get_scheduler),
):
    """
    Delete a task.

    Args:
        task_id: Task ID
        task_repo: Task repository
        scheduler: Task scheduler

    Raises:
        HTTPException: If task not found
    """
    deleted = await task_repo.delete(task_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task '{task_id}' not found",
        )

    # Reload scheduler
    if scheduler:
        await scheduler.reload_tasks()

    logger.info(f"Deleted task {task_id}", extra={"task_id": task_id})


@router.post("/tasks/{task_id}/enable", response_model=TaskResponse)
async def set_task_enabled(
    task_id: str,
    request: TaskEnableRequest,
    task_repo: TaskRepository = Depends(get_task_repository),
    scheduler=Depends(get_scheduler),
):
    """
    Enable or disable a task.

    Args:
        task_id: Task ID
        request: Enable/disable request
        task_repo: Task repository
        scheduler: Task scheduler

    Returns:
        Updated task

    Raises:
        HTTPException: If task not found
    """
    task = await task_repo.get_or_404(task_id)

    # Update enabled status
    updated_task = await task_repo.update(task_id, {"enabled": request.enabled})

    # Reload scheduler
    if scheduler:
        await scheduler.reload_tasks()

    action = "enabled" if request.enabled else "disabled"
    logger.info(f"{action.capitalize()} task {task_id}", extra={"task_id": task_id})

    return TaskResponse.model_validate(updated_task)
