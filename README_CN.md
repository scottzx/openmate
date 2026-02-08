# OpenMate

基于 Claude 的智能任务调度器。

## 功能特性

- **Claude 执行引擎**: 所有任务通过 Claude CLI 执行
- **YAML 配置**: 使用提示词模板、调度规则和输出验证定义任务
- **全局 MCP 集成**: 在所有任务间共享 MCP 服务器
- **Web 管理界面**: 现代化的 React 任务管理界面
- **实时监控**: 基于 WebSocket 的执行日志流式传输
- **会话恢复**: 继续中断的 Claude 对话
- **异步执行**: 任务后台运行，客户端断开不受影响
- **钉钉集成**: 通过钉钉 IM 进行对话式 Claude 交互，支持会话持久化

## 前置条件

在安装 OpenMate 之前，需要全局安装并配置 Claude CLI (Claude Code)。

### 1. 安装 Claude CLI

```bash
# 使用 npm（推荐）
npm install -g @anthropic-ai/claude-code

# 或使用 yarn
yarn global add @anthropic-ai/claude-code
```

### 2. 配置 Claude CLI

设置你的 Anthropic API 密钥：

```bash
# 设置 API 密钥
export ANTHROPIC_API_KEY="your_api_key_here"

# 可选：设置自定义 Base URL（用于企业部署）
export ANTHROPIC_BASE_URL="https://api.anthropic.com"
```

验证安装：

```bash
# 检查 Claude CLI 版本
claude --version

# 测试 CLI（应该成功响应）
echo "你好，Claude！" | claude -p -
```

### 3. 配置认证

Claude CLI 可以通过环境变量或配置文件进行配置：

**通过环境变量：**

```bash
# 添加到 ~/.bashrc 或 ~/.zshrc
export ANTHROPIC_API_KEY="sk-ant-api03-..."
export ANTHROPIC_BASE_URL="https://api.anthropic.com"  # 可选
```

**通过配置文件：**

创建 `~/.claude/config.json`：

```json
{
  "apiKey": "sk-ant-api03-...",
  "baseUrl": "https://api.anthropic.com"
}
```

更多详情请参阅 [Claude Code 文档](https://docs.anthropic.com/claude-code)。

## 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 创建配置文件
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

# 设置钉钉凭据（可选，用于钉钉集成）
export DINGTALK_CLIENT_ID="your_app_key"
export DINGTALK_CLIENT_SECRET="your_app_secret"

# 启动守护进程
python -m openmate.daemon.process start

# 启动 API 服务
uvicorn openmate.api.main:app --reload --port 8000

# 启动前端
cd web && npm install && npm run dev
```

## 架构

```
Web 浏览器 (React)          钉钉 IM
    ↓                              ↓
FastAPI 后端 ←→ 钉钉管理器
    ↓
守护进程 (APScheduler)
    ↓
Claude CLI 执行器
    ↓
SQLite 数据库
```

## 配置

### 钉钉集成

OpenMate 支持通过钉钉 IM 进行对话式 Claude 交互，实现多轮对话和会话持久化。

#### 配置步骤

1. **创建钉钉应用**

   - 访问 [钉钉开放平台](https://open.dingtalk.com/)
   - 创建企业内部应用，获取 `AppKey` (client_id) 和 `AppSecret` (client_secret)
   - 在应用设置中启用"机器人"能力

2. **配置 OpenMate**

   在 [`config/settings.yaml`](config/settings.yaml) 中添加：

   ```yaml
   dingtalk:
     enabled: true                                    # 启用钉钉集成
     client_id: ${DINGTALK_CLIENT_ID}                 # 钉钉 Client ID (AppKey)
     client_secret: ${DINGTALK_CLIENT_SECRET}         # 钉钉 Client Secret (AppSecret)
   ```

3. **设置环境变量**

   ```bash
   export DINGTALK_CLIENT_ID="your_app_key"
   export DINGTALK_CLIENT_SECRET="your_app_secret"
   ```

#### 功能特性

- **Stream 模式**: 使用钉钉官方 Stream SDK 实现实时消息处理
- **会话持久化**: 每个对话维护 Claude 会话状态，支持多轮对话
- **会话恢复**: 自动恢复之前的会话，实现连续对话
- **命令支持**: 发送 `/clean` 清除对话状态，开启新会话
- **MCP 集成**: 所有配置的 MCP 服务器在钉钉对话中可用

#### 架构

```
钉钉服务器
    ↓ Stream API
DingTalkStreamClient (dingtalk_client.py)
    ↓ 消息
DingTalkManager (dingtalk_manager.py)
    ↓
DingTalkSessionManager (dingtalk_session_manager.py)
    ↓ 会话映射
ClaudeExecutor → Claude CLI
```

#### API 端点

- `GET /api/dingtalk/status` - 获取钉钉连接状态
- `POST /api/dingtalk/reconnect` - 强制重连钉钉 Stream

#### 会话管理

每个钉钉对话映射到一个存储在数据库中的 Claude 会话 ID ([`DingTalkSession`](openmate/models/dingtalk_session.py) 模型)。当你发送消息时：

1. OpenMate 检查对话是否存在现有会话
2. 如果存在，恢复之前的 Claude 会话
3. 消息连同完整对话上下文发送给 Claude
4. 新会话 ID 被保存用于后续消息

#### 故障排查

- **无法接收消息**: 检查设置中 `dingtalk.enabled` 是否为 `true`
- **连接问题**: 使用 `/api/dingtalk/reconnect` 强制重连
- **会话未持久化**: 验证数据库连接，检查 `dingtalk_sessions` 表

### 任务配置

参见 [config/tasks.yaml](config/tasks.yaml) 了解任务定义，[config/.mcp.json](config/.mcp.json) 了解 MCP 服务器配置。

## 开发命令

### 后端 (Python)

```bash
# 安装依赖
pip install -e .

# 运行开发服务器
uvicorn openmate.api.main:app --reload --port 8000

# 运行代码检查 (ruff, black, mypy)
ruff check openmate
black --check openmate
mypy openmate

# 运行测试
pytest

# 运行特定测试文件
pytest tests/test_api.py
pytest tests/test_execution.py

# 通过 CLI 控制守护进程
openmate start       # 启动守护进程
openmate stop        # 停止守护进程
openmate restart     # 重启守护进程
openmate status      # 查看守护进程状态
```

### 前端 (React)

```bash
cd web

# 安装依赖
pnpm install

# 运行开发服务器
pnpm dev

# 构建生产版本
pnpm build

# 运行代码检查
pnpm lint
```

## 许可证

MIT
