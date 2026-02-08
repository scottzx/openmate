"""Dependency injection for FastAPI routes."""

from typing import AsyncGenerator

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from openmate.models.database import get_session
from openmate.models.crud import ExecutionRepository, TaskRepository

# Singleton instances (will be set by main app)
_scheduler: any = None
_ws_manager: any = None
_dingtalk_manager: any = None


def set_scheduler(scheduler):
    """Set global scheduler instance."""
    global _scheduler
    _scheduler = scheduler


def set_ws_manager(ws_manager):
    """Set global WebSocket manager instance."""
    global _ws_manager
    _ws_manager = ws_manager


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Get database session.

    Yields:
        Database session
    """
    async with get_session() as session:
        yield session


async def get_task_repository(
    session: AsyncSession = Depends(get_db),
) -> AsyncGenerator[TaskRepository, None]:
    """
    Get task repository.

    Args:
        session: Database session

    Yields:
        Task repository
    """
    yield TaskRepository(session)


async def get_execution_repository(
    session: AsyncSession = Depends(get_db),
) -> AsyncGenerator[ExecutionRepository, None]:
    """
    Get execution repository.

    Args:
        session: Database session

    Yields:
        Execution repository
    """
    yield ExecutionRepository(session)


async def get_scheduler():
    """
    Get scheduler instance (returns None if not initialized).

    Returns:
        Task scheduler or None
    """
    return _scheduler


async def require_scheduler():
    """
    Get scheduler instance (raises if not initialized).

    Returns:
        Task scheduler

    Raises:
        HTTPException: If scheduler not initialized
    """
    if _scheduler is None:
        from fastapi import HTTPException

        raise HTTPException(status_code=503, detail="Scheduler not initialized")
    return _scheduler


async def get_ws_manager():
    """
    Get WebSocket manager instance.

    Returns:
        WebSocket manager

    Raises:
        HTTPException: If WebSocket manager not initialized
    """
    if _ws_manager is None:
        from fastapi import HTTPException

        raise HTTPException(status_code=503, detail="WebSocket manager not initialized")
    return _ws_manager


def set_dingtalk_manager(dingtalk_manager):
    """
    Set global DingTalk manager instance.

    Args:
        dingtalk_manager: DingTalk manager instance
    """
    global _dingtalk_manager
    _dingtalk_manager = dingtalk_manager


async def get_dingtalk_manager():
    """
    Get DingTalk manager instance (returns None if not initialized).

    Returns:
        DingTalk manager or None
    """
    return _dingtalk_manager
