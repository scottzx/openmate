"""FastAPI application for OpenMate."""

import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from openmate.core.config import ConfigLoader
from openmate.core.scheduler import TaskScheduler
from openmate.models.database import init_db
from openmate.utils.exceptions import (
    CLIError,
    ConfigurationError,
    ExecutionError,
    OpenMateError,
    SchedulerError,
    TaskNotFoundError,
)
from openmate.utils.logger import get_logger, setup_logging

logger = get_logger(__name__)

# Global instances
settings: ConfigLoader | None = None
scheduler: TaskScheduler | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    global settings, scheduler

    logger.info("Starting OpenMate API")

    # Setup logging
    setup_logging(log_level="INFO", log_dir=None)

    # Load configuration
    settings = ConfigLoader()

    try:
        global_settings = settings.load_settings()
        logger.info(f"Loaded configuration: {global_settings}")
    except FileNotFoundError:
        logger.warning("Configuration file not found, using defaults")

    # Import all models to ensure they're registered with Base metadata
    # This must be done before init_db() so tables are created
    from openmate.models.dingtalk_session import DingTalkSession
    from openmate.models.execution import ExecutionLog, TaskExecution
    from openmate.models.task import Task

    # Initialize database
    try:
        await init_db(
            database_url=global_settings.database.url,
            echo=global_settings.database.echo,
        )
        logger.info("Database initialized")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}", exc_info=True)
        raise

    # Note: Scheduler is started separately (via daemon or CLI)
    # We don't auto-start it here for flexibility

    # Initialize DingTalk if enabled
    if global_settings.dingtalk.enabled:
        try:
            from openmate.api.deps import set_dingtalk_manager
            from openmate.core.dingtalk_manager import DingTalkManager

            # Get MCP config path if available
            mcp_config_path = None
            if global_settings.mcp.config_path:
                from pathlib import Path

                mcp_config_path = Path(global_settings.mcp.config_path)

            dingtalk_manager = DingTalkManager(
                config=global_settings.dingtalk,
                mcp_config_path=mcp_config_path,
            )
            await dingtalk_manager.start()

            # Set global instance
            set_dingtalk_manager(dingtalk_manager)
            logger.info("DingTalk integration initialized")
        except Exception as e:
            logger.error(f"Failed to initialize DingTalk: {e}", exc_info=True)

    yield

    # Shutdown
    logger.info("Shutting down OpenMate API")

    if scheduler:
        await scheduler.stop()

    # Stop DingTalk
    from openmate.api.deps import get_dingtalk_manager

    dingtalk_mgr = await get_dingtalk_manager()
    if dingtalk_mgr:
        await dingtalk_mgr.stop()
        logger.info("DingTalk integration stopped")


# Create FastAPI app
app = FastAPI(
    title="OpenMate API",
    description="Claude-based task scheduler for intelligent automation",
    version="0.1.0",
    lifespan=lifespan,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request ID middleware
@app.middleware("http")
async def request_id_middleware(request: Request, call_next):
    """Add request ID to all requests."""
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id

    logger.debug(f"{request.method} {request.url.path}", extra={"request_id": request_id})

    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    return response


# Exception handlers
@app.exception_handler(TaskNotFoundError)
async def task_not_found_handler(request: Request, exc: TaskNotFoundError):
    """Handle task not found errors."""
    return JSONResponse(
        status_code=404,
        content={
            "error": "Task not found",
            "detail": str(exc),
            "request_id": getattr(request.state, "request_id", None),
        },
    )


@app.exception_handler(ConfigurationError)
async def configuration_error_handler(request: Request, exc: ConfigurationError):
    """Handle configuration errors."""
    return JSONResponse(
        status_code=500,
        content={
            "error": "Configuration error",
            "detail": str(exc),
            "request_id": getattr(request.state, "request_id", None),
        },
    )


@app.exception_handler(SchedulerError)
async def scheduler_error_handler(request: Request, exc: SchedulerError):
    """Handle scheduler errors."""
    return JSONResponse(
        status_code=500,
        content={
            "error": "Scheduler error",
            "detail": str(exc),
            "request_id": getattr(request.state, "request_id", None),
        },
    )


@app.exception_handler(ExecutionError)
async def execution_error_handler(request: Request, exc: ExecutionError):
    """Handle execution errors."""
    return JSONResponse(
        status_code=500,
        content={
            "error": "Execution error",
            "detail": str(exc),
            "request_id": getattr(request.state, "request_id", None),
        },
    )


@app.exception_handler(CLIError)
async def cli_error_handler(request: Request, exc: CLIError):
    """Handle CLI errors."""
    return JSONResponse(
        status_code=500,
        content={
            "error": "CLI error",
            "detail": str(exc),
            "request_id": getattr(request.state, "request_id", None),
        },
    )


@app.exception_handler(OpenMateError)
async def openmate_error_handler(request: Request, exc: OpenMateError):
    """Handle generic OpenMate errors."""
    return JSONResponse(
        status_code=500,
        content={
            "error": "OpenMate error",
            "detail": str(exc),
            "request_id": getattr(request.state, "request_id", None),
        },
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Handle unexpected errors."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "detail": str(exc),
            "request_id": getattr(request.state, "request_id", None),
        },
    )


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": "OpenMate API",
        "version": "0.1.0",
        "description": "Claude-based task scheduler for intelligent automation",
        "docs": "/docs",
    }


# Health check
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "openmate-api"}


# Import routes
from openmate.api.routes import daemon, dingtalk, executions, tasks

# Register routes
app.include_router(tasks.router, prefix="/api/v1", tags=["tasks"])
app.include_router(executions.router, prefix="/api/v1", tags=["executions"])
app.include_router(daemon.router, prefix="/api/v1", tags=["daemon"])
app.include_router(dingtalk.router, prefix="/api/v1", tags=["dingtalk"])
