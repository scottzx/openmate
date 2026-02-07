# Backend Engineer Tasks

## Project: OpenMate - Claude-Based Task Scheduler

**Total Estimated Time**: 40-50 hours
**Tech Stack**: Python 3.11+, FastAPI, SQLAlchemy, APScheduler, WebSockets

---

## Phase 1: Foundation (Week 1)

### Task 1.1: Project Setup & Configuration
**Priority**: P0 (Critical)
**Estimated Time**: 2 hours
**Status**: ✅ Completed

**Description**:
- Create project structure
- Set up virtual environment with uv
- Install dependencies (FastAPI, SQLAlchemy, APScheduler, etc.)
- Create base configuration files

**Deliverables**:
- [x] `pyproject.toml`
- [x] `requirements.txt`
- [x] `.gitignore`
- [x] Virtual environment `.venv`

---

### Task 1.2: Configuration Loader
**Priority**: P0
**Estimated Time**: 3 hours
**Dependencies**: Task 1.1

**Description**:
Implement YAML configuration loader with environment variable interpolation.

**File**: [openmate/core/config.py](../openmate/core/config.py)

**Requirements**:
```python
class ConfigLoader:
    def load_settings(self) -> Dict[str, Any]
    def load_tasks(self) -> Dict[str, Any]
    def load_mcp_config(self) -> Dict[str, Any]
```

**Support**:
- Load `config/settings.yaml`
- Load `config/tasks.yaml`
- Load `config/.mcp.json`
- Environment variable interpolation: `${VAR}` and `${VAR:-default}`

**Acceptance Criteria**:
- [ ] Can load global settings from YAML
- [ ] Can load task definitions
- [ ] Can load MCP server configuration
- [ ] Environment variables are properly interpolated
- [ ] Throws clear error on missing required env vars
- [ ] Unit tests with 80%+ coverage

---

### Task 1.3: Database Models & ORM
**Priority**: P0
**Estimated Time**: 4 hours
**Dependencies**: Task 1.1

**Description**:
Create SQLAlchemy models for tasks and executions.

**Files**:
- [openmate/models/database.py](../openmate/models/database.py) - Database setup
- [openmate/models/task.py](../openmate/models/task.py) - Task model
- [openmate/models/execution.py](../openmate/models/execution.py) - TaskExecution model

**Schema**:

```python
# Task Model
class Task(Base):
    id: str (PK)
    name: str
    description: str
    enabled: bool
    schedule_type: str  # cron, interval, none
    schedule_expression: str
    system_prompt: str
    user_prompt_template: str
    output_format: str
    json_schema: JSON
    timeout: int
    max_retries: int
    retry_delay: int
    retry_on_failure: bool
    claude_model: str
    required_env_vars: List[str]

# TaskExecution Model
class TaskExecution(Base):
    id: str (PK, UUID)
    task_id: str (FK)
    status: Enum  # pending, running, completed, failed, timeout, cancelled
    attempt_number: int
    claude_session_id: str
    scheduled_at: datetime
    started_at: datetime
    completed_at: datetime
    duration_seconds: int
    output_text: str
    output_json: JSON
    error_message: str
    retry_scheduled_at: datetime
```

**Acceptance Criteria**:
- [ ] Database auto-creates on first run
- [ ] Tables created with correct schema
- [ ] Foreign key relationships work
- [ ] Indexes on frequently queried fields
- [ ] Migration strategy in place (even if simple)
- [ ] Can seed test data

---

## Phase 2: Core Execution Engine (Week 2)

### Task 2.1: Claude CLI Executor
**Priority**: P0
**Estimated Time**: 6 hours
**Dependencies**: Task 1.3

**Description**:
Implement the core executor that calls Claude CLI and handles output.

**File**: [openmate/core/executor.py](../openmate/core/executor.py)

**Requirements**:
```python
class ClaudeExecutor:
    def execute(
        self,
        task: Task,
        execution: TaskExecution,
        mcp_config_path: Path,
        env_vars: Dict[str, str],
        resume_session_id: Optional[str] = None
    ) -> TaskExecution
```

**Key Features**:
1. **Command Building**:
   ```python
   cmd = [
       "claude", "-p",
       "--output-format", task.output_format,
       "--mcp-config", str(mcp_config_path),
   ]
   ```

2. **Subprocess Execution**:
   - Use `subprocess.run` with timeout
   - Capture stdout/stderr
   - Handle timeout exceptions

3. **Output Parsing**:
   - Parse JSON output if `output_format == "json"`
   - Validate against `json_schema` if provided
   - Extract Claude session ID from stderr

4. **Error Handling**:
   - Catch subprocess errors
   - Handle timeouts
   - Log errors to execution record

**Acceptance Criteria**:
- [ ] Can execute simple prompt and get output
- [ ] JSON output is correctly parsed
- [ ] JSON schema validation works
- [ ] Session ID is extracted and saved
- [ ] Timeout handling works correctly
- [ ] Error messages are captured
- [ ] Environment variables are passed to subprocess

---

### Task 2.2: Task Scheduler
**Priority**: P0
**Estimated Time**: 5 hours
**Dependencies**: Task 1.3, Task 2.1

**Description**:
Implement APScheduler wrapper that loads tasks and executes them.

**File**: [openmate/core/scheduler.py](../openmate/core/scheduler.py)

**Requirements**:
```python
class TaskScheduler:
    def start(self)
    def stop(self)
    def reload_tasks(self)
    def trigger_task(self, task_id: str)
```

**Key Features**:
1. **Load Tasks from DB**:
   - Query enabled tasks
   - Schedule cron tasks with `CronTrigger`
   - Schedule interval tasks with `IntervalTrigger`

2. **Execution Workflow**:
   - Create `TaskExecution` record
   - Call `ClaudeExecutor`
   - Update execution status
   - Handle retries

3. **Job Management**:
   - Add/remove jobs dynamically
   - Handle task updates
   - Track next run time

**Acceptance Criteria**:
- [ ] Scheduler starts and stops cleanly
- [ ] Cron tasks fire at correct times
- [ ] Interval tasks fire correctly
- [ ] Tasks create execution records
- [ ] Failed tasks retry according to config
- [ ] Can reload tasks without restart
- [ ] Manual task trigger works

---

## Phase 3: FastAPI Backend (Week 3)

### Task 3.1: FastAPI Application Setup
**Priority**: P0
**Estimated Time**: 2 hours
**Dependencies**: Task 2.2

**Description**:
Create FastAPI application with CORS and middleware.

**File**: [openmate/api/main.py](../openmate/api/main.py)

**Requirements**:
- CORS configuration for frontend
- Global exception handler
- Request ID middleware
- API versioning prefix `/api/v1`

**Acceptance Criteria**:
- [ ] FastAPI app starts without errors
- [ ] CORS allows frontend origin
- [ ] Root endpoint returns API info
- [ ] Health check endpoint works
- [ ] Swagger UI available at `/docs`

---

### Task 3.2: Task Management API
**Priority**: P0
**Estimated Time**: 4 hours
**Dependencies**: Task 3.1

**Description**:
CRUD endpoints for task management.

**File**: [openmate/api/routes/tasks.py](../openmate/api/routes/tasks.py)

**Endpoints**:
- `GET /api/v1/tasks` - List all tasks
- `GET /api/v1/tasks/{id}` - Get task details
- `POST /api/v1/tasks` - Create task
- `PUT /api/v1/tasks/{id}` - Update task
- `DELETE /api/v1/tasks/{id}` - Delete task
- `POST /api/v1/tasks/{id}/enable` - Enable task
- `POST /api/v1/tasks/{id}/disable` - Disable task

**Acceptance Criteria**:
- [ ] All endpoints return correct status codes
- [ ] Validation errors return 400 with details
- [ ] Task updates trigger scheduler reload
- [ ] Delete cascades to executions
- [ ] API responses match OpenAPI schema

---

### Task 3.3: Execution History API
**Priority**: P0
**Estimated Time**: 3 hours
**Dependencies**: Task 3.1

**Description**:
Endpoints for querying execution history.

**File**: [openmate/api/routes/executions.py](../openmate/api/routes/executions.py)

**Endpoints**:
- `GET /api/v1/executions` - List executions (paginated, filterable)
- `GET /api/v1/executions/{id}` - Get execution details
- `POST /api/v1/executions/run` - Trigger task manually
- `POST /api/v1/executions/{id}/resume` - Resume Claude session
- `DELETE /api/v1/executions/{id}` - Cancel running execution

**Acceptance Criteria**:
- [ ] Pagination works (page, page_size)
- [ ] Filtering by task_id, status works
- [ ] Manual trigger creates execution and runs
- [ ] Resume endpoint passes session_id to executor
- [ ] Cancel stops running subprocess

---

### Task 3.4: Daemon Control API
**Priority**: P1
**Estimated Time**: 2 hours
**Dependencies**: Task 3.1, Task 2.2

**Description**:
Endpoints for controlling the daemon process.

**File**: [openmate/api/routes/daemon.py](../openmate/api/routes/daemon.py)

**Endpoints**:
- `GET /api/v1/daemon/status` - Get daemon status
- `POST /api/v1/daemon/start` - Start daemon
- `POST /api/v1/daemon/stop` - Stop daemon
- `POST /api/v1/daemon/restart` - Restart daemon

**Acceptance Criteria**:
- [ ] Status returns running/stopped + PID
- [ ] Start launches daemon process
- [ ] Stop sends SIGTERM to daemon
- [ ] Restart does stop + start
- [ ] Status checks PID file

---

## Phase 4: WebSocket & Async (Week 4)

### Task 4.1: WebSocket Manager
**Priority**: P0
**Estimated Time**: 4 hours
**Dependencies**: Task 3.1

**Description**:
Implement WebSocket connection manager for real-time updates.

**File**: [openmate/api/routes/websocket.py](../openmate/api/routes/websocket.py)

**Requirements**:
```python
class ConnectionManager:
    async def connect(self, execution_id: str, websocket: WebSocket)
    async def disconnect(self, execution_id: str)
    async def broadcast(self, execution_id: str, message: dict)
    async def send_log(self, execution_id: str, log_line: str)
```

**WebSocket Endpoints**:
- `WS /api/v1/ws/execution/{id}` - Execution log stream
- `WS /api/v1/ws/status` - Global status updates

**Acceptance Criteria**:
- [ ] Clients can connect to execution stream
- [ ] Log lines are broadcast to connected clients
- [ ] Disconnects are handled gracefully
- [ ] Multiple clients can subscribe to same execution
- [ ] Status updates push to all subscribers
- [ ] Connection cleanup on disconnect

---

### Task 4.2: Async Execution with Streaming
**Priority**: P0
**Estimated Time**: 5 hours
**Dependencies**: Task 2.1, Task 4.1

**Description**:
Convert executor to async with real-time log streaming.

**File**: [openmate/core/executor.py](../openmate/core/executor.py)

**Changes**:
1. Use `asyncio.create_subprocess_exec` instead of `subprocess.run`
2. Stream stdout line by line
3. Write logs to database as they arrive
4. Broadcast logs via WebSocket

**Implementation**:
```python
async def execute_async(
    execution_id: str,
    websocket: Optional[WebSocket] = None
):
    process = await asyncio.create_subprocess_exec(
        *claude_cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )

    async for line in process.stdout:
        # Persist to DB (for recovery)
        await db.append_log(execution_id, line.decode())

        # Broadcast to WebSocket (if connected)
        if websocket:
            await manager.send_log(execution_id, line.decode())
```

**Acceptance Criteria**:
- [ ] Execution runs asynchronously
- [ ] Logs stream in real-time
- [ ] Database persists logs incrementally
- [ ] WebSocket disconnect doesn't stop execution
- [ ] Can reconnect and recover logs from DB
- [ ] Session ID is saved after completion

---

### Task 4.3: Session Resume Logic
**Priority**: P1
**Estimated Time**: 3 hours
**Dependencies**: Task 4.2

**Description**:
Implement three resume modes: continue, retry, branch.

**File**: [openmate/core/executor.py](../openmate/core/executor.py)

**Resume Modes**:
1. **Continue**: Use `--resume <session_id>`
2. **Retry**: Re-run with original prompt
3. **Branch**: Create new session based on history

**API**:
```python
async def resume_execution(
    execution_id: str,
    mode: str = "continue"
) -> TaskExecution
```

**Acceptance Criteria**:
- [ ] Continue mode resumes Claude session
- [ ] Retry mode creates new execution
- [ ] Branch mode preserves history
- [ ] Timeout triggers auto-save for resume
- [ ] Previous output available for context

---

## Phase 5: Integration & Polish (Week 5)

### Task 5.1: Daemon Process
**Priority**: P1
**Estimated Time**: 4 hours
**Dependencies**: Task 2.2

**Description**:
Implement background daemon with proper signal handling.

**File**: [openmate/daemon/process.py](../openmate/daemon/process.py)

**Requirements**:
- Double-fork to daemonize
- PID file management
- Signal handling (SIGTERM, SIGINT, SIGHUP)
- Graceful shutdown
- Log redirection to file

**Acceptance Criteria**:
- [ ] Daemon forks to background
- [ ] PID file created/cleaned up
- [ ] SIGTERM triggers graceful shutdown
- [ ] Logs write to file
- [ ] Can check if daemon is running
- [ ] Zombie processes don't accumulate

---

### Task 5.2: MCP Integration
**Priority**: P1
**Estimated Time**: 2 hours
**Dependencies**: Task 2.1

**Description**:
Integrate global MCP server configuration.

**File**: [openmate/core/mcp_manager.py](../openmate/core/mcp_manager.py)

**Requirements**:
- Load `.mcp.json`
- Validate MCP server config
- Pass `--mcp-config` to Claude CLI
- Test MCP server connectivity

**Acceptance Criteria**:
- [ ] MCP config loaded from file
- [ ] Env vars interpolated in MCP config
- [ ] Claude receives MCP config
- [ ] Can use MCP tools in tasks

---

### Task 5.3: Logging & Monitoring
**Priority**: P2
**Estimated Time**: 3 hours
**Dependencies**: All previous tasks

**Description**:
Add comprehensive logging and metrics.

**File**: [openmate/utils/logger.py](../openmate/utils/logger.py)

**Requirements**:
- Structured logging (JSON format)
- Log levels: DEBUG, INFO, WARNING, ERROR
- Log rotation (10MB, 5 backups)
- Execution metrics (count, duration, success rate)

**Acceptance Criteria**:
- [ ] Logs write to file and console
- [ ] Log rotation works
- [ ] Each execution has unique trace ID
- [ ] Metrics exposed at `/metrics` endpoint
- [ ] Performance logging for slow tasks

---

### Task 5.4: Error Handling & Validation
**Priority**: P1
**Estimated Time**: 3 hours
**Dependencies**: All API tasks

**Description**:
Improve error handling and request validation.

**Requirements**:
- Pydantic models for all requests
- Custom exception handlers
- Validation error responses
- Rate limiting (optional)

**Acceptance Criteria**:
- [ ] All requests use Pydantic models
- [ ] Validation errors are user-friendly
- [ ] 500 errors log stack traces
- [ ] Database errors handled gracefully
- [ ] Claude CLI errors propagated to API

---

### Task 5.5: Documentation
**Priority**: P2
**Estimated Time**: 2 hours
**Dependencies**: All tasks

**Description**:
Write API documentation and deployment guide.

**Deliverables**:
- [ ] API documentation (auto-generated from docstrings)
- [ ] Deployment guide (systemd, docker)
- [ ] Configuration reference
- [ ] Troubleshooting guide

---

## Summary

### Critical Path
1. Task 1.1 → Task 1.2 → Task 1.3 → Task 2.1 → Task 2.2 → Task 3.1 → Task 3.2 → Task 4.2

### Parallel Work Opportunities
- **Week 2**: Task 2.1 (Core) + Task 3.1 (API Setup)
- **Week 3**: Task 3.2 (Tasks API) + Task 3.3 (Executions API) - parallel development
- **Week 4**: Task 4.1 (WebSocket) + Task 5.1 (Daemon) - different developers

### Testing Strategy
- Unit tests for each module (pytest)
- Integration tests for API endpoints
- E2E tests with test database
- Load testing for concurrent executions

### Definition of Done
- [ ] All tasks completed with acceptance criteria met
- [ ] Code review approved
- [ ] Unit tests pass (80%+ coverage)
- [ ] Integration tests pass
- [ ] Documentation complete
- [ ] Deployed to staging environment

---

## Next Steps

1. **Immediate**: Start with Task 1.2 (Config Loader) and Task 1.3 (Database Models)
2. **Week 1**: Complete Phase 1 (Foundation)
3. **Week 2**: Complete Phase 2 (Core Execution)
4. **Week 3**: Complete Phase 3 (FastAPI Backend)
5. **Week 4**: Complete Phase 4 (WebSocket & Async)
6. **Week 5**: Complete Phase 5 (Integration & Polish)
