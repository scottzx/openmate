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
- **DingTalk Integration**: Conversational Claude via DingTalk IM with session persistence

## Prerequisites

Before installing OpenMate, you need to set up Claude CLI (Claude Code) globally.

### 1. Install Claude CLI

```bash
# Using npm (recommended)
npm install -g @anthropic-ai/claude-code

# Or using yarn
yarn global add @anthropic-ai/claude-code
```

### 2. Configure Claude CLI

Set up your Anthropic API key:

```bash
# Set your API key
export ANTHROPIC_API_KEY="your_api_key_here"

# Optional: Set custom base URL (for enterprise deployments)
export ANTHROPIC_BASE_URL="https://api.anthropic.com"
```

Verify your installation:

```bash
# Check Claude CLI version
claude --version

# Test the CLI (should respond successfully)
echo "Hello, Claude!" | claude -p -
```

### 3. Configure Authentication

Claude CLI can be configured via environment variables or config file:

**Via Environment Variables:**

```bash
# Add to ~/.bashrc or ~/.zshrc
export ANTHROPIC_API_KEY="sk-ant-api03-..."
export ANTHROPIC_BASE_URL="https://api.anthropic.com"  # Optional
```

**Via Config File:**

Create `~/.claude/config.json`:

```json
{
  "apiKey": "sk-ant-api03-...",
  "baseUrl": "https://api.anthropic.com"
}
```

For more details, see [Claude Code documentation](https://docs.anthropic.com/claude-code).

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
  url: sqlite+aiosqlite:///data/openmate.db

dingtalk:
  enabled: true
  client_id: \${DINGTALK_CLIENT_ID}
  client_secret: \${DINGTALK_CLIENT_SECRET}
EOF

# Set DingTalk credentials (optional, for DingTalk integration)
export DINGTALK_CLIENT_ID="your_app_key"
export DINGTALK_CLIENT_SECRET="your_app_secret"

# Start daemon
python -m openmate.daemon.process start

# Start API server
uvicorn openmate.api.main:app --reload --port 8000

# Start frontend
cd web && npm install && npm run dev
```

## Architecture

```
Web Browser (React)          DingTalk IM
    ↓                              ↓
FastAPI Backend ←→ DingTalk Manager
    ↓
Daemon Process (APScheduler)
    ↓
Claude CLI Executor
    ↓
SQLite Database
```

## Configuration

### DingTalk Integration

OpenMate supports conversational Claude via DingTalk IM, enabling multi-turn conversations with session persistence.

#### Setup

1. **Create DingTalk App**

   - Go to [DingTalk Open Platform](https://open.dingtalk.com/)
   - Create an internal app and get `AppKey` (client_id) and `AppSecret` (client_secret)
   - Enable "Chatbot" capability in your app settings

2. **Configure OpenMate**

   Add to [`config/settings.yaml`](config/settings.yaml):

   ```yaml
   dingtalk:
     enabled: true                                    # Enable DingTalk integration
     client_id: ${DINGTALK_CLIENT_ID}                 # DingTalk Client ID (AppKey)
     client_secret: ${DINGTALK_CLIENT_SECRET}         # DingTalk Client Secret (AppSecret)
   ```

3. **Set Environment Variables**

   ```bash
   export DINGTALK_CLIENT_ID="your_app_key"
   export DINGTALK_CLIENT_SECRET="your_app_secret"
   ```

#### Features

- **Stream Mode**: Uses official DingTalk Stream SDK for real-time message handling
- **Session Persistence**: Each conversation maintains Claude session state for multi-turn conversations
- **Session Resumption**: Previous sessions are automatically resumed for continuous conversation
- **Commands**: Send `/clean` to clear conversation state and start a fresh session
- **MCP Integration**: All configured MCP servers are available in DingTalk conversations

#### Architecture

```
DingTalk Server
    ↓ Stream API
DingTalkStreamClient (dingtalk_client.py)
    ↓ Messages
DingTalkManager (dingtalk_manager.py)
    ↓
DingTalkSessionManager (dingtalk_session_manager.py)
    ↓ Session Mapping
ClaudeExecutor → Claude CLI
```

#### API Endpoints

- `GET /api/dingtalk/status` - Get DingTalk connection status
- `POST /api/dingtalk/reconnect` - Force reconnect to DingTalk Stream

#### Session Management

Each DingTalk conversation is mapped to a Claude session ID stored in the database ([`DingTalkSession`](openmate/models/dingtalk_session.py) model). When you send a message:

1. OpenMate checks for an existing session for your conversation
2. If found, it resumes the previous Claude session
3. Your message is sent to Claude with full conversation context
4. The new session ID is saved for future messages

#### Troubleshooting

- **Messages not received**: Check that `dingtalk.enabled` is `true` in settings
- **Connection issues**: Use `/api/dingtalk/reconnect` to force reconnection
- **Session not persisting**: Verify database connection and check `dingtalk_sessions` table

### Task Configuration

See [config/tasks.yaml](config/tasks.yaml) for task definitions and [config/.mcp.json](config/.mcp.json) for MCP server configuration.

## License

MIT
