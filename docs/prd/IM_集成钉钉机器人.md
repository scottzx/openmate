# 使用钉钉官方 SDK 实现完整的 Stream 模式集成

## Context

当前 OpenMate 已实现了一个**简化版本**的钉钉集成，使用 HTTP REST API 发送消息。但这无法接收钉钉的实时消息推送，导致无法实现真正的 IM 对话功能。

### 当前实现的问题

1. **❌ 无法接收消息**：只有 HTTP 发送功能，没有 WebSocket 接收
2. **❌ `connected: false`**：没有真正的 Stream 连接
3. **❌ 无法双向通信**：用户无法在钉钉中与机器人对话
4. **✅ 基础架构完整**：会话管理、数据库、配置都已就绪

### 改进目标

使用钉钉官方 Python SDK (`dingtalk-stream-sdk`) 实现：

1. **✅ 完整的 Stream 模式**：建立 WebSocket 长连接
2. **✅ 实时消息接收**：接收钉钉群聊 @机器人消息
3. **✅ 双向通信**：完整的 IM 对话功能
4. **✅ 保留现有功能**：会话管理、/clean 命令、数据库映射

## 实现方案

### 核心设计原则

- **使用官方 SDK**：安装 `dingtalk-stream-sdk` 并集成
- **最小化改动**：只重写 `dingtalk_client.py`，保留其他文件
- **保留现有架构**：会话管理、数据库、配置、管理器都保持不变
- **异步优先**：SDK 本身是异步的，与 FastAPI 架构完美契合

### 关键决策

**为什么只重写 dingtalk_client.py？**

现有架构已经很好：
- ✅ [`dingtalk_session_manager.py`](openmate/core/dingtalk_session_manager.py) - 会话管理完整
- ✅ [`dingtalk_manager.py`](openmate/core/dingtalk_manager.py) - 消息处理流程完善
- ✅ [`models/dingtalk_session.py`](openmate/models/dingtalk_session.py) - 数据库模型正确
- ❌ [`dingtalk_client.py`](openmate/core/dingtalk_client.py) - **需要重写，使用官方 SDK**

只需要替换客户端的底层实现，其他层无需改动！

### 需要修改的文件

#### 1. 钉钉客户端（完全重写）
**文件**: [`openmate/core/dingtalk_client.py`](openmate/core/dingtalk_client.py)

**当前实现**（简化版）：
```python
# 使用 httpx 手动调用 REST API
# 无法接收消息，只能发送
class DingTalkStreamClient:
    def __init__(self, client_id, client_secret, on_message_callback):
        self._access_token = None
        self._connected = False  # 实际上是 False
```

**新实现**（使用官方 SDK）：
```python
import dingtalk_stream
from dingtalk_stream import AckMessage, ChatbotMessage

class DingTalkStreamClient:
    """使用钉钉官方 SDK 的 Stream 客户端"""

    def __init__(self, client_id: str, client_secret: str, on_message_callback: Callable):
        self.client_id = client_id
        self.client_secret = client_secret
        self.on_message_callback = on_message_callback
        self._client = None
        self._message_handler = None

    async def start(self) -> None:
        """启动 Stream 连接"""
        # 创建凭证
        credential = dingtalk_stream.Credential(
            client_id=self.client_id,
            client_secret=self.client_secret
        )

        # 创建消息处理器
        self._message_handler = DingTalkMessageHandler(
            message_callback=self.on_message_callback
        )

        # 创建客户端
        self._client = dingtalk_stream.DingTalkStreamClient(credential)

        # 注册回调处理器
        self._client.register_callback_handler(
            ChatbotMessage.TOPIC,  # '/v1.0/im/bot/messages/get'
            self._message_handler
        )

        # 启动连接（阻塞，需要在后台任务中运行）
        # 注意：SDK 的 start_forever() 是阻塞的
        # 需要在 asyncio task 中运行

    async def stop(self) -> None:
        """停止连接"""
        if self._client:
            # SDK 没有直接的 stop 方法
            # 需要通过 cancel task 来停止
            pass

    async def send_text(self, conversation_id: str, text: str) -> dict:
        """发送文本消息"""
        # 使用消息处理器的方法发送
        # self._message_handler.reply_text(text, incoming_message)
        pass

    @property
    def is_connected(self) -> bool:
        """检查连接状态"""
        return self._client is not None and self._message_handler is not None


class DingTalkMessageHandler(dingtalk_stream.ChatbotHandler):
    """钉钉消息处理器"""

    def __init__(self, message_callback: Callable):
        super().__init__()
        self.message_callback = message_callback

    async def process(self, callback: dingtalk_stream.CallbackMessage):
        """处理接收到的消息"""
        try:
            # 解析消息
            incoming_message = ChatbotMessage.from_dict(callback.data)

            # 提取消息内容
            message_data = {
                "conversation_id": incoming_message.conversation_id,
                "sender_id": incoming_message.sender_id,
                "sender_nick": incoming_message.sender_nick,
                "sender_staff_id": incoming_message.sender_staff_id,
                "conversation_type": incoming_message.conversation_type,  # 1:单聊, 2:群聊
                "content": {
                    "text": incoming_message.text.content if incoming_message.text else None,
                },
                "session_webhook": incoming_message.session_webhook,
                "at_users": incoming_message.at_users,
            }

            # 调用回调处理消息
            await self.message_callback(message_data)

            return AckMessage.STATUS_OK, "OK"

        except Exception as e:
            logger.error(f"Error processing message: {e}", exc_info=True)
            return AckMessage.STATUS_SYSTEM_EXCEPTION, str(e)
```

**关键改动**：
1. 使用 `dingtalk_stream.Credential` 创建凭证
2. 使用 `dingtalk_stream.DingTalkStreamClient` 建立连接
3. 创建 `DingTalkMessageHandler` 继承 `ChatbotHandler`
4. 在 `process()` 方法中处理消息并调用回调

#### 2. 钉钉管理器（小幅修改）
**文件**: [`openmate/core/dingtalk_manager.py`](openmate/core/dingtalk_manager.py)

**需要修改的地方**：

1. **启动方法** - 需要在后台任务中运行 SDK：
```python
async def start(self) -> None:
    """启动钉钉集成"""
    logger.info("Starting DingTalk integration...")

    # 创建客户端（已使用官方 SDK）
    await self.client.start()

    # SDK 的 start_forever() 是阻塞的
    # 需要在 asyncio 后台任务中运行
    # 这里需要特殊处理
```

2. **消息处理方法** - 适配新的消息格式：
```python
async def _handle_message(self, message_data: dict) -> None:
    """
    处理接收到的消息

    Args:
        message_data: 从 SDK 传递的消息数据
    """
    try:
        # 提取字段（使用 SDK 的命名）
        conversation_id = message_data.get("conversation_id")
        sender_id = message_data.get("sender_id")
        sender_nick = message_data.get("sender_nick")

        # 提取文本内容
        content = message_data.get("content", {})
        text = content.get("text") if content else None

        if not text:
            return

        # 检查 /clean 命令
        if text.strip() == "/clean":
            await self._handle_clean_command(conversation_id)
            return

        # 执行 Claude 对话
        await self._execute_claude_conversation(conversation_id, text)

    except Exception as e:
        logger.error(f"Error handling message: {e}", exc_info=True)
```

3. **发送回复方法** - 使用 session_webhook：
```python
async def _send_reply(self, conversation_id: str, text: str, session_webhook: str) -> None:
    """
    发送回复到钉钉

    Args:
        conversation_id: 会话 ID
        text: 回复文本
        session_webhook: SDK 提供的 webhook URL
    """
    import requests

    payload = {
        "msgtype": "text",
        "text": {"content": text},
    }

    response = requests.post(session_webhook, json=payload)
    response.raise_for_status()
```

**注意**：需要在 `_handle_message` 中传递 `session_webhook` 给发送方法。

#### 3. 依赖包
**文件**: [`requirements.txt`](requirements.txt)

**添加**：
```
dingtalk-stream>=1.0.0
requests>=2.31.0  # 用于 session_webhook 发送消息
```

**安装命令**：
```bash
pip install dingtalk-stream requests
```

#### 4. 其他文件（无需修改）

以下文件**保持不变**，因为它们的设计已经很好：

- ✅ [`openmate/core/dingtalk_session_manager.py`](openmate/core/dingtalk_session_manager.py) - 会话管理
- ✅ [`openmate/models/dingtalk_session.py`](openmate/models/dingtalk_session.py) - 数据库模型
- ✅ [`openmate/core/config.py`](openmate/core/config.py) - 配置模型（已完成）
- ✅ [`openmate/api/deps.py`](openmate/api/deps.py) - 依赖注入（已完成）
- ✅ [`openmate/api/main.py`](openmate/api/main.py) - 应用初始化（已完成）
- ✅ [`openmate/api/routes/dingtalk.py`](openmate/api/routes/dingtalk.py) - API 路由（已完成）
- ✅ [`config/settings.yaml`](config/settings.yaml) - 配置文件（已完成）
- ✅ [`.env`](.env) - 环境变量（已设置）

### 关键挑战和解决方案

#### 挑战 1：SDK 的 `start_forever()` 是阻塞的

**问题**：`dingtalk_stream.DingTalkStreamClient.start_forever()` 是一个**阻塞方法**，会一直运行直到程序结束。但 FastAPI 的 `lifespan()` 需要 **非阻塞**地启动。

**解决方案**：在 asyncio 后台任务中运行

```python
# 在 DingTalkStreamClient 中
async def start(self) -> None:
    """启动 Stream 连接"""
    self._client = dingtalk_stream.DingTalkStreamClient(self._credential)
    self._client.register_callback_handler(
        ChatbotMessage.TOPIC,
        self._message_handler
    )

    # 在后台任务中运行
    loop = asyncio.get_event_loop()
    self._task = loop.run_in_executor(None, self._client.start_forever)
```

**或者更简单**：直接调用 `start_forever()`，因为它在内部处理了事件循环：

```python
def start_forever(self) -> None:
    """启动 Stream 连接（阻塞）"""
    # SDK 内部会启动 asyncio loop
    self._client.start_forever()
```

然后在 `main.py` 中：

```python
# 在 lifespan 中
if global_settings.dingtalk.enabled:
    dingtalk_manager = DingTalkManager(...)
    # 注意：这里不能用 await
    # 需要在单独的线程中运行
    import threading
    thread = threading.Thread(target=dingtalk_manager.start_forever, daemon=True)
    thread.start()
```

#### 挑战 2：如何发送回复消息

**问题**：SDK 不提供直接的 `send_text()` 方法，而是通过 `session_webhook` 发送。

**解决方案**：

1. 在消息处理器中保存 `incoming_message.session_webhook`
2. 使用 `requests.post()` 发送到 webhook

```python
# 在 DingTalkMessageHandler.process() 中
async def process(self, callback):
    incoming_message = ChatbotMessage.from_dict(callback.data)

    # 保存 webhook URL
    self.current_webhook = incoming_message.session_webhook

    # 处理消息...

# 在 DingTalkManager 中
def _send_reply(self, text: str):
    """通过 webhook 发送回复"""
    if not self.client._message_handler.current_webhook:
        logger.error("No webhook available")
        return

    response = requests.post(
        self.client._message_handler.current_webhook,
        json={
            "msgtype": "text",
            "text": {"content": text},
        }
    )
    response.raise_for_status()
```

#### 挑战 3：异步消息处理

**问题**：`ChatbotHandler.process()` 方法是 `async` 的，但 SDK 可能在不同线程中调用。

**解决方案**：
- SDK 支持异步处理器
- 确保所有 I/O 操作都是异步的
- 使用 `asyncio.run_coroutine_threadsafe()` 进行线程间通信

### 完整的消息处理流程

```
1. 用户在钉钉群聊中 @机器人 发送 "你好"
   ↓
2. 钉钉服务器通过 WebSocket 推送消息
   ↓
3. DingTalkStreamClient (SDK) 接收消息
   ↓
4. DingTalkMessageHandler.process() 被调用
   ↓
5. 解析消息数据：
   - conversation_id: "cidxxxxx"
   - sender_id: "user123"
   - text: "你好"
   - session_webhook: "https://..."
   ↓
6. 调用 on_message_callback(message_data)
   ↓
7. DingTalkManager._handle_message() 处理
   ↓
8. 检查是否 /clean 命令 → 否
   ↓
9. 从数据库获取 session_id:
   SELECT claude_session_id FROM dingtalk_sessions
   WHERE conversation_id = 'cidxxxxx'
   ↓
10. 首次对话，session_id = None
   ↓
11. 创建临时 Task 对象
   ↓
12. 调用 ClaudeExecutor.execute(..., resume_session_id=None)
   ↓
13. Claude CLI 执行：
    claude -p "你好" --output-format json
   ↓
14. 返回结果：
    - output_text: "你好！有什么我可以帮助你的吗？"
    - claude_session_id: "sk_1234567890"
   ↓
15. 保存到数据库：
    INSERT INTO dingtalk_sessions VALUES ('cidxxxxx', 'sk_1234567890')
   ↓
16. 通过 session_webhook 发送回复：
    POST https://... { "msgtype": "text", "text": {"content": "你好！..."} }
   ↓
17. 钉钉群聊显示机器人回复
```

### 实现步骤

#### 步骤 1：安装依赖
```bash
pip install dingtalk-stream requests
```

#### 步骤 2：重写 dingtalk_client.py
- 创建 `DingTalkStreamClient` 类（使用 SDK）
- 创建 `DingTalkMessageHandler` 类
- 实现消息接收和回调

#### 步骤 3：修改 dingtalk_manager.py
- 适配新的消息数据格式
- 实现 `session_webhook` 发送回复
- 处理 SDK 的阻塞启动问题

#### 步骤 4：测试
- 启动服务，检查日志确认 WebSocket 连接
- 在钉钉群聊中 @机器人发送测试消息
- 验证多轮对话和 `/clean` 命令

### 关键文件清单

**需要修改**（仅 2 个文件）：
1. [`openmate/core/dingtalk_client.py`](openmate/core/dingtalk_client.py) - **完全重写**，使用官方 SDK
2. [`openmate/core/dingtalk_manager.py`](openmate/core/dingtalk_manager.py) - **小幅修改**，适配 SDK 消息格式

**无需修改**（已就绪）：
- [`openmate/core/dingtalk_session_manager.py`](openmate/core/dingtalk_session_manager.py) - 会话管理
- [`openmate/models/dingtalk_session.py`](openmate/models/dingtalk_session.py) - 数据库模型
- 配置和依赖注入相关文件（已完成）

### 验证和测试

#### 1. 安装 SDK
```bash
pip install dingtalk-stream requests
```

#### 2. 启动服务
```bash
export $(cat .env | xargs)
uvicorn openmate.api.main:app --port 8080
```

#### 3. 检查日志
确认看到以下日志：
```
INFO: DingTalk integration initialized
INFO: DingTalk Stream connection established  # ← 关键！
```

#### 4. 测试接收消息
在钉钉群聊中 @机器人 发送消息：
- "你好" → 应该收到回复
- "介绍一下自己" → 应该收到回复  
- "/clean" → 应该收到 "✅ Conversation cleared"

#### 5. 测试多轮对话
1. 第一条：我叫小明 → 回复：你好小明！
2. 第二条：我叫什么？ → 回复：你叫小明
3. 第三条：/clean → ✅ 会话已清除
4. 第四条：我叫什么？ → 回复：我不知道你的名字（新会话）

#### 6. 检查连接状态
```bash
curl http://localhost:8080/api/v1/status
# 预期返回：{"enabled": true, "connected": true}  ← connected 从 false 变为 true！
```

### 预期结果

完成后的效果：
- ✅ `connected: true` - 真正的 Stream WebSocket 连接
- ✅ 可以在钉钉群聊中 @机器人 进行对话
- ✅ 支持多轮对话，保持上下文
- ✅ `/clean` 命令清除会话
- ✅ 自动重连机制（SDK 内置）

### 参考资料

- [钉钉 Stream 模式官方文档](https://open.dingtalk.com/document/development/introduction-to-stream-mode)
- [钉钉 Python SDK GitHub](https://github.com/open-dingtalk/dingtalk-stream-sdk-python)
- [机器人接收消息](https://open.dingtalk.com/document/dingstart/robot-receive-message)
- [机器人回复消息](https://open.dingtalk.com/document/dingstart/robot-reply-and-send-messages)
