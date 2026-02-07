"""Daemon control API routes."""

from fastapi import APIRouter, Depends, HTTPException, status

from openmate.api.deps import get_scheduler
from openmate.api.schemas.daemon import (
    DaemonOperationResponse,
    DaemonStatusResponse,
    DaemonStartRequest,
)
from openmate.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter()


@router.get("/daemon/status", response_model=DaemonStatusResponse)
async def get_daemon_status(
    scheduler=Depends(get_scheduler),
):
    """
    Get daemon status.

    Args:
        scheduler: Task scheduler

    Returns:
        Daemon status
    """
    if not scheduler:
        return DaemonStatusResponse(status="stopped", pid=None, active_jobs=0)

    # Check if scheduler is running
    is_running = scheduler.scheduler.running if hasattr(scheduler, "scheduler") else False

    if not is_running:
        return DaemonStatusResponse(status="stopped", pid=None, active_jobs=0)

    # Get active jobs count
    active_jobs = len(scheduler.scheduler.get_jobs()) if hasattr(scheduler, "scheduler") else 0

    return DaemonStatusResponse(
        status="running",
        pid=None,  # PID would be set by daemon process
        active_jobs=active_jobs,
    )


@router.post("/daemon/start", response_model=DaemonOperationResponse)
async def start_daemon(
    request: DaemonStartRequest = None,
    scheduler=Depends(get_scheduler),
):
    """
    Start the daemon.

    Args:
        request: Start request
        scheduler: Task scheduler

    Returns:
        Operation response
    """
    if scheduler is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Scheduler not initialized",
        )

    # Check if already running
    if hasattr(scheduler, "scheduler") and scheduler.scheduler.running:
        return DaemonOperationResponse(
            success=False, message="Daemon is already running", pid=None
        )

    # Start scheduler
    await scheduler.start()

    logger.info("Daemon started")

    return DaemonOperationResponse(
        success=True,
        message="Daemon started successfully",
        pid=None,  # PID would be set by actual daemon process
    )


@router.post("/daemon/stop", response_model=DaemonOperationResponse)
async def stop_daemon(
    scheduler=Depends(get_scheduler),
):
    """
    Stop the daemon.

    Args:
        scheduler: Task scheduler

    Returns:
        Operation response
    """
    if scheduler is None:
        return DaemonOperationResponse(success=True, message="Daemon not running", pid=None)

    # Stop scheduler
    await scheduler.stop()

    logger.info("Daemon stopped")

    return DaemonOperationResponse(success=True, message="Daemon stopped successfully", pid=None)


@router.post("/daemon/restart", response_model=DaemonOperationResponse)
async def restart_daemon(
    scheduler=Depends(get_scheduler),
):
    """
    Restart the daemon.

    Args:
        scheduler: Task scheduler

    Returns:
        Operation response
    """
    if scheduler is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Scheduler not initialized",
        )

    # Stop and start
    await scheduler.stop()
    await scheduler.start()

    logger.info("Daemon restarted")

    return DaemonOperationResponse(success=True, message="Daemon restarted successfully", pid=None)
