"""DingTalk integration manager for bridging IM with Claude CLI."""

import logging
from pathlib import Path
from typing import Any

from openmate.core.config import DingTalkConfig
from openmate.core.dingtalk_client import DingTalkStreamClient
from openmate.core.dingtalk_session_manager import DingTalkSessionManager
from openmate.core.executor import ClaudeExecutor
from openmate.models.database import get_session

logger = logging.getLogger(__name__)


class DingTalkManager:
    """Manager for DingTalk integration.

    Handles message flow between DingTalk and Claude CLI,
    managing conversation state and session resumption.
    """

    def __init__(
        self,
        config: DingTalkConfig,
        mcp_config_path: Path | None = None,
    ):
        """
        Initialize DingTalk manager.

        Args:
            config: DingTalk configuration
            mcp_config_path: Path to MCP server configuration
        """
        self.config = config
        self.client = DingTalkStreamClient(
            client_id=config.client_id,
            client_secret=config.client_secret,
            on_message_callback=self._handle_message,
        )
        self.session_manager = DingTalkSessionManager()
        self.executor = ClaudeExecutor(mcp_config_path=mcp_config_path)
        self._system_prompt = "You are a helpful AI assistant."

    async def start(self) -> None:
        """Start DingTalk integration."""
        logger.info("Starting DingTalk integration...")
        await self.client.start()
        logger.info("DingTalk integration started")

    async def stop(self) -> None:
        """Stop DingTalk integration."""
        logger.info("Stopping DingTalk integration...")
        await self.client.stop()
        logger.info("DingTalk integration stopped")

    async def _handle_message(self, message: dict) -> None:
        """
        Handle incoming message from DingTalk.

        Args:
            message: Message data dict from SDK
        """
        try:
            # Extract fields using SDK's naming convention
            conversation_id = message.get("conversation_id")
            sender_id = message.get("sender_id", "unknown")
            sender_nick = message.get("sender_nick", "unknown")
            session_webhook = message.get("session_webhook")

            if not conversation_id:
                logger.warning("Received message without conversation_id")
                return

            # Extract text content
            content = message.get("content", {})
            text = content.get("text") if content else None

            if not text:
                logger.warning(f"Received message without text content: {message}")
                return

            logger.info(
                f"Received message from {sender_nick} in {conversation_id}: {text[:100]}"
            )

            # Check for /clean command
            if text.strip() == "/clean":
                await self._handle_clean_command(conversation_id, session_webhook)
                return

            # Execute Claude conversation
            await self._execute_claude_conversation(conversation_id, text, session_webhook)

        except Exception as e:
            logger.error(f"Error handling message: {e}", exc_info=True)

    def _extract_text(self, content: dict) -> str | None:
        """
        Extract text from message content.

        Args:
            content: Message content dict

        Returns:
            Text content or None
        """
        # SDK provides text directly in content.text
        return content.get("text")

    async def _handle_clean_command(self, conversation_id: str, session_webhook: str | None = None) -> None:
        """
        Handle /clean command to clear conversation state.

        Args:
            conversation_id: DingTalk conversation ID
            session_webhook: Webhook URL for sending reply
        """
        cleared = await self.session_manager.clear_session(conversation_id)

        if cleared:
            message = "✅ Conversation cleared. Starting fresh session."
            logger.info(f"Cleared session for conversation {conversation_id}")
        else:
            message = "✅ No previous session found. Already fresh!"
            logger.info(f"No session to clear for conversation {conversation_id}")

        await self._send_reply(message, session_webhook)

    async def _execute_claude_conversation(
        self,
        conversation_id: str,
        user_message: str,
        session_webhook: str | None = None,
    ) -> None:
        """
        Execute Claude conversation and send reply.

        Args:
            conversation_id: DingTalk conversation ID
            user_message: User's message text
            session_webhook: Webhook URL for sending reply
        """
        try:
            # Get existing session or create new one
            session_id = await self.session_manager.get_session_id(conversation_id)

            # Create a temporary task-like object for the executor
            task = self._create_temp_task(user_message)

            # Create a minimal execution object
            from openmate.models.execution import ExecutionStatus, TaskExecution

            execution = TaskExecution(
                id="temp",
                task_id="dingtalk_im",
                status=ExecutionStatus.PENDING,
                attempt_number=1,
            )

            # Execute with or without session resumption
            execution = self.executor.execute(
                task=task,
                execution=execution,
                resume_session_id=session_id,
            )

            # Extract response and session ID
            response_text = execution.output_text or "No response from Claude"
            new_session_id = execution.claude_session_id

            # Update session mapping
            if new_session_id:
                await self.session_manager.set_session_id(conversation_id, new_session_id)
                logger.info(f"Updated session {new_session_id} for conversation {conversation_id}")

            # Send reply to DingTalk
            await self._send_reply(response_text, session_webhook)

        except Exception as e:
            logger.error(f"Error executing Claude conversation: {e}", exc_info=True)
            error_message = f"❌ Error processing your message: {str(e)}"
            await self._send_reply(error_message, session_webhook)

    async def _send_reply(self, text: str, session_webhook: str | None) -> None:
        """
        Send reply message through DingTalk webhook.

        Args:
            text: Reply text content
            session_webhook: Webhook URL from SDK
        """
        if not session_webhook:
            logger.error("No session_webhook available for sending reply")
            return

        try:
            import requests

            payload = {
                "msgtype": "text",
                "text": {"content": text},
            }

            response = requests.post(session_webhook, json=payload)
            response.raise_for_status()

            logger.info(f"Reply sent successfully: {text[:50]}...")

        except Exception as e:
            logger.error(f"Failed to send reply: {e}", exc_info=True)

    def _create_temp_task(self, user_prompt: str) -> Any:
        """
        Create a temporary task object for execution.

        Args:
            user_prompt: User's message as prompt

        Returns:
            Task-like object with necessary attributes
        """
        from openmate.models.task import Task

        # Create a simple Task object
        task = Task(
            id="dingtalk_im",
            name="DingTalk IM",
            description="Interactive conversation via DingTalk",
            enabled=True,
            schedule_type="none",
            schedule_expression="",
            system_prompt=self._system_prompt,
            user_prompt_template=user_prompt,
            output_format="json",
            json_schema=None,
            timeout=120,
            max_retries=0,
            retry_delay=60,
            retry_on_failure=False,
            claude_model="sonnet",
            required_env_vars=[],
        )

        # Override the user_prompt_template with actual message
        task.user_prompt_template = user_prompt

        return task
