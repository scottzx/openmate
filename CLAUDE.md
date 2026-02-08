# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

OpenMate is a Claude-based task scheduler for intelligent automation. It combines:
- **Python Backend** (FastAPI) - Task scheduling and execution via Claude CLI
- **React Frontend** (Vite + TypeScript + shadcn/ui) - Web GUI for task management
- **APScheduler** - Cron/interval-based scheduling
- **SQLite** - Task and execution persistence
- **WebSocket** - Real-time execution log streaming

## Architecture

```
Web Browser (React + Zustand)
    ↓ HTTP + WebSocket
FastAPI Backend (openmate/api/)
    ↓
TaskScheduler (openmate/core/scheduler.py)
    ↓
ClaudeExecutor (openmate/core/executor.py)
    ↓
Claude CLI subprocess
    ↓
SQLite Database (openmate/models/)
```

### Key Components

**Backend Core ([`openmate/core/`](openmate/core/))**
- [`executor.py`](openmate/core/executor.py) - Sync Claude CLI subprocess execution
- [`async_executor.py`](openmate/core/async_executor.py) - Async execution with real-time streaming
- [`scheduler.py`](openmate/core/scheduler.py) - APScheduler integration, cron/interval triggers
- [`config.py`](openmate/core/config.py) - YAML config loader with env var interpolation
- [`mcp_manager.py`](openmate/core/mcp_manager.py) - MCP server management
- [`dingtalk_manager.py`](openmate/core/dingtalk_manager.py) - DingTalk IM integration for conversational Claude
- [`dingtalk_client.py`](openmate/core/dingtalk_client.py) - DingTalk Stream API client
- [`dingtalk_session_manager.py`](openmate/core/dingtalk_session_manager.py) - Session state per DingTalk conversation

**API Layer ([`openmate/api/`](openmate/api/))**
- [`main.py`](openmate/api/main.py) - FastAPI app setup, exception handlers, middleware
- [`routes/tasks.py`](openmate/api/routes/tasks.py) - CRUD operations for tasks
- [`routes/executions.py`](openmate/api/routes/executions.py) - Execution management
- [`routes/daemon.py`](openmate/api/routes/daemon.py) - Daemon process control
- [`routes/websocket.py`](openmate/api/routes/websocket.py) - Real-time log streaming
- [`routes/dingtalk.py`](openmate/api/routes/dingtalk.py) - DingTalk integration status/control

**Models ([`openmate/models/`](openmate/models/))**
- [`task.py`](openmate/models/task.py) - Task SQLAlchemy model
- [`execution.py`](openmate/models/execution.py) - TaskExecution model with Claude API metrics
- [`crud.py`](openmate/models/crud.py) - TaskRepository, ExecutionRepository
- [`database.py`](openmate/models/database.py) - Async SQLAlchemy setup

**Frontend ([`web/src/`](web/src/))**
- `api/` - Axios API client with TypeScript types
- `store/index.ts` - Zustand state management
- `pages/` - Dashboard, Tasks, Executions, TaskEditor pages
- `components/` - Reusable UI components (shadcn/ui)

**Daemon ([`openmate/daemon/`](openmate/daemon/))**
- [`process.py`](openmate/daemon/process.py) - Daemon process management with PID file, signal handling

**CLI ([`openmate/cli/`](openmate/cli/))**
- [`main.py`](openmate/cli/main.py) - CLI for daemon control (start/stop/restart/status)

## Development Commands

### Backend (Python)

```bash
# Install dependencies
pip install -e .

# Run development server
uvicorn openmate.api.main:app --reload --port 8000

# Run linting (ruff, black, mypy)
ruff check openmate
black --check openmate
mypy openmate

# Run tests
pytest

# Run specific test file
pytest tests/test_api.py
pytest tests/test_execution.py

# Control daemon via CLI
openmate start       # Start daemon
openmate stop        # Stop daemon
openmate restart     # Restart daemon
openmate status      # Show daemon status
```

### Frontend (React)

```bash
cd web

# Install dependencies
pnpm install

# Run dev server
pnpm dev

# Build for production
pnpm build

# Run linter
pnpm lint
```

## Configuration

Configuration files in [`config/`](config/):
- `settings.yaml` - Global settings (Claude model, database, scheduler)
- `tasks.yaml` - Task definitions with schedules
- `.mcp.json` - MCP server configuration

Environment variable interpolation supported: `${VAR:-default}`

## DingTalk Integration

OpenMate supports conversational Claude via DingTalk IM. When enabled:

- **Stream Mode** - Uses official DingTalk Stream SDK for real-time message handling
- **Session Management** - Each conversation maintains Claude session state for multi-turn conversations
- **Session Resumption** - Previous sessions are resumed automatically for continuous conversation
- **Commands** - `/clean` command clears conversation state and starts fresh session

DingTalk configuration in [`settings.yaml`](config/settings.yaml) under `dingtalk` section:
- `client_id`, `client_secret` - DingTalk app credentials
- `enabled` - Toggle integration on/off

Session state managed by [`DingTalkSessionManager`](openmate/core/dingtalk_session_manager.py) maps DingTalk conversation IDs to Claude session IDs.

## Task Execution Flow

1. **Schedule/Trigger** - Task triggered via cron/interval or manual API call
2. **Create Execution** - [`TaskScheduler._create_execution()`](openmate/core/scheduler.py:229) creates execution record
3. **Execute** - [`ClaudeExecutor.execute()`](openmate/core/executor.py:30) runs Claude CLI subprocess
4. **Stream Logs** - Async executor streams stdout/stderr via WebSocket
5. **Persist Results** - Output, Claude API metrics, session ID stored to database
6. **Retry on Failure** - If configured, retry scheduled with delay

## Claude CLI Integration

Tasks execute via Claude CLI with:
- `-p` flag - Read prompt from stdin
- `--output-format json` - Structured JSON output
- `--mcp-config` - Share MCP servers across tasks
- `--resume SESSION_ID` - Continue interrupted conversations
- `--skip-permission-check` - Bypass Claude's "Are you sure?" prompts for automated execution

Claude session IDs are extracted from stderr and stored for resumption.

## Frontend State Management

Zustand store ([`web/src/store/index.ts`](web/src/store/index.ts)) manages:
- `tasks` - Cached task list
- `executions` - Execution history
- `daemonStatus` - Scheduler running state
- `selectedTask`, `selectedExecution` - UI selection state

API client ([`web/src/api/client.ts`](web/src/api/client.ts)) uses axios with base URL from `VITE_API_URL`.

## Database Models

**Task** ([`openmate/models/task.py`](openmate/models/task.py))
- `id`, `name`, `description`, `enabled`
- `schedule_type` (cron/interval/none), `schedule_expression`
- `system_prompt`, `user_prompt_template`
- `output_format` (text/json), `json_schema`
- `timeout`, `max_retries`, `retry_delay`, `retry_on_failure`
- `claude_model`, `required_env_vars`

**TaskExecution** ([`openmate/models/execution.py`](openmate/models/execution.py))
- `task_id`, `status` (pending/running/completed/failed/timeout)
- `output_text`, `output_json`, `error_message`
- `claude_session_id` - For resuming conversations
- `duration_ms`, `duration_api_ms`, `num_turns`, `total_cost_usd` - Claude API metrics
- `usage_stats` - Token usage breakdown
- `request_uuid` - Claude request identifier
- Logs table with `stream_type` (stdout/stderr)

**DingTalkSession** ([`openmate/models/dingtalk_session.py`](openmate/models/dingtalk_session.py))
- `conversation_id` - DingTalk conversation identifier
- `claude_session_id` - Associated Claude session for resumption
- `created_at`, `updated_at` - Session timestamps

## Key Patterns

- **Session Resume** - Store `claude_session_id` from execution, pass via `--resume` flag
- **Real-time Logs** - WebSocket subscribed to execution ID, streams line-by-line
- **Environment Interpolation** - Use `${VAR:-default}` in config for secrets
- **Async/Await** - Backend uses async SQLAlchemy, frontend uses async/await
- **Type Safety** - Backend Pydantic models, frontend TypeScript types
- **DingTalk Conversations** - Map DingTalk `conversation_id` to Claude `session_id` for multi-turn IM sessions
- **Daemon Signals** - SIGTERM/SIGINT handlers trigger graceful shutdown with PID file cleanup
