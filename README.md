# OpenMate

Claude-based task scheduler for intelligent automation.

## Features

- **Claude as Execution Engine**: All tasks executed through Claude CLI
- **YAML Configuration**: Define tasks with prompt templates, schedules, and output validation
- **Global MCP Integration**: Share MCP servers across all tasks
- **Web GUI**: Modern React interface for task management
- **Real-time Monitoring**: WebSocket-based execution logs
- **Session Resume**: Continue interrupted Claude conversations
- **Async Execution**: Tasks run in background, survive client disconnects

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Create configuration
cat > config/settings.yaml << EOF
claude:
  model: sonnet
  timeout: 300

mcp:
  config_path: config/.mcp.json

scheduler:
  timezone: UTC
  max_workers: 3

database:
  url: sqlite:///data/openmate.db
EOF

# Start daemon
python -m openmate.daemon.process start

# Start API server
uvicorn openmate.api.main:app --reload --port 8000

# Start frontend
cd web && npm install && npm run dev
```

## Architecture

```
Web Browser (React)
    ↓ HTTP + WebSocket
FastAPI Backend
    ↓
Daemon Process (APScheduler)
    ↓
Claude CLI Executor
    ↓
SQLite Database
```

## Configuration

See [config/tasks.yaml](config/tasks.yaml) for task definitions and [config/.mcp.json](config/.mcp.json) for MCP server configuration.

## License

MIT
