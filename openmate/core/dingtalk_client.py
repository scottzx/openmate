"""DingTalk Stream client using official SDK."""

import asyncio
import logging
from typing import Awaitable, Callable

import dingtalk_stream
from dingtalk_stream import AckMessage, ChatbotMessage

logger = logging.getLogger(__name__)


class DingTalkMessageHandler(dingtalk_stream.ChatbotHandler):
    """Handler for DingTalk chatbot messages."""

    def __init__(self, message_callback: Callable[[dict], Awaitable[None]]):
        """
        Initialize message handler.

        Args:
            message_callback: Async callback for processing messages
        """
        super().__init__()
        self.message_callback = message_callback
        self.current_webhook: str | None = None
        self.current_message: ChatbotMessage | None = None

    async def process(self, callback: dingtalk_stream.CallbackMessage):
        """
        Process incoming chatbot message.

        Args:
            callback: Callback message from DingTalk

        Returns:
            Tuple of (status, message)
        """
        try:
            # Parse message
            incoming_message = ChatbotMessage.from_dict(callback.data)

            # Save webhook URL for sending replies
            self.current_webhook = incoming_message.session_webhook
            self.current_message = incoming_message

            # Extract message data
            message_data = {
                "conversation_id": incoming_message.conversation_id,
                "sender_id": incoming_message.sender_id,
                "sender_nick": incoming_message.sender_nick,
                "sender_staff_id": incoming_message.sender_staff_id,
                "conversation_type": incoming_message.conversation_type,
                "content": {
                    "text": incoming_message.text.content if incoming_message.text else None,
                },
                "session_webhook": incoming_message.session_webhook,
                "at_users": incoming_message.at_users,
                "conversation_title": incoming_message.conversation_title,
            }

            logger.info(
                f"Received message from {incoming_message.sender_nick} in {incoming_message.conversation_id}: {message_data['content']['text'][:50] if message_data['content']['text'] else ''}"
            )

            # Call the message callback
            await self.message_callback(message_data)

            return AckMessage.STATUS_OK, "OK"

        except Exception as e:
            logger.error(f"Error processing message: {e}", exc_info=True)
            return AckMessage.STATUS_SYSTEM_EXCEPTION, str(e)


class DingTalkStreamClient:
    """DingTalk Stream client using official SDK."""

    def __init__(
        self,
        client_id: str,
        client_secret: str,
        on_message_callback: Callable[[dict], Awaitable[None]],
    ):
        """
        Initialize DingTalk Stream client.

        Args:
            client_id: DingTalk AppKey (Client ID)
            client_secret: DingTalk AppSecret (Client Secret)
            on_message_callback: Async callback for incoming messages
        """
        self.client_id = client_id
        self.client_secret = client_secret
        self.on_message_callback = on_message_callback
        self._client: dingtalk_stream.DingTalkStreamClient | None = None
        self._message_handler: DingTalkMessageHandler | None = None
        self._thread: any = None

    @property
    def is_connected(self) -> bool:
        """Check if Stream connection is active."""
        return self._client is not None and self._message_handler is not None

    def start_forever(self) -> None:
        """
        Start Stream connection (blocking).

        This method blocks until the program is interrupted.
        Should be run in a separate thread.
        """
        logger.info("Starting DingTalk Stream connection...")

        # Create credential
        credential = dingtalk_stream.Credential(
            client_id=self.client_id,
            client_secret=self.client_secret,
        )

        # Create message handler
        self._message_handler = DingTalkMessageHandler(
            message_callback=self.on_message_callback
        )

        # Create client
        self._client = dingtalk_stream.DingTalkStreamClient(credential)

        # Register callback handler
        self._client.register_callback_handler(
            ChatbotMessage.TOPIC,  # '/v1.0/im/bot/messages/get'
            self._message_handler
        )

        logger.info("DingTalk Stream connection established")

        # Start the client (blocking)
        self._client.start_forever()

    async def start(self) -> None:
        """
        Start Stream connection in background thread.

        This is a non-blocking version that runs the client in a daemon thread.
        """
        import threading

        if self._thread is not None:
            logger.warning("DingTalk client is already running")
            return

        # Start in a daemon thread
        self._thread = threading.Thread(target=self.start_forever, daemon=True)
        self._thread.start()

        # Wait a bit for connection to establish
        await asyncio.sleep(1)

        if self._thread.is_alive():
            logger.info("DingTalk client started in background thread")
        else:
            logger.error("Failed to start DingTalk client")

    async def stop(self) -> None:
        """Stop Stream connection."""
        logger.info("Stopping DingTalk Stream connection...")

        # SDK doesn't provide a clean shutdown method
        # The daemon thread will be terminated when the process exits
        self._client = None
        self._message_handler = None
        self._thread = None

        logger.info("DingTalk Stream connection stopped")

    def get_current_webhook(self) -> str | None:
        """Get the current session webhook URL for sending replies."""
        if self._message_handler:
            return self._message_handler.current_webhook
        return None

    def get_current_message(self) -> ChatbotMessage | None:
        """Get the current incoming message."""
        if self._message_handler:
            return self._message_handler.current_message
        return None
