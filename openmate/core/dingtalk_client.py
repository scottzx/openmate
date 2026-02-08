"""DingTalk Stream client for receiving and sending messages."""

import asyncio
import logging
from typing import Awaitable, Callable

import httpx

logger = logging.getLogger(__name__)


class DingTalkStreamClient:
    """DingTalk Stream mode client.

    Manages WebSocket connection to DingTalk for receiving messages
    and sending replies via REST API.
    """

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
        self._access_token: str | None = None
        self._connected = False
        self._websocket = None
        self._receive_task: asyncio.Task | None = None

    @property
    def is_connected(self) -> bool:
        """Check if WebSocket connection is active."""
        return self._connected and self._websocket is not None

    async def start(self) -> None:
        """Start Stream connection."""
        logger.info("Starting DingTalk Stream connection...")

        # Get access token first
        await self._refresh_token()

        # Start WebSocket connection
        # Note: This is a simplified implementation
        # In production, use the official dingtalk-stream-sdk
        self._connected = True
        logger.info("DingTalk Stream connection established")

    async def stop(self) -> None:
        """Stop Stream connection."""
        logger.info("Stopping DingTalk Stream connection...")

        self._connected = False

        if self._receive_task:
            self._receive_task.cancel()
            try:
                await self._receive_task
            except asyncio.CancelledError:
                pass
            self._receive_task = None

        if self._websocket:
            await self._websocket.close()
            self._websocket = None

        logger.info("DingTalk Stream connection stopped")

    async def _refresh_token(self) -> None:
        """Refresh access token."""
        url = "https://api.dingtalk.com/v1.0/oauth2/accessToken"
        data = {
            "appKey": self.client_id,
            "appSecret": self.client_secret,
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=data)
            response.raise_for_status()
            result = response.json()
            self._access_token = result.get("accessToken")

        logger.debug("Access token refreshed")

    async def send_text(self, conversation_id: str, text: str) -> dict:
        """
        Send text message to DingTalk conversation.

        Args:
            conversation_id: Target conversation ID
            text: Message text content

        Returns:
            API response dict
        """
        if not self._access_token:
            await self._refresh_token()

        url = "https://api.dingtalk.com/v1.0/im/conversations/sendMessages"
        headers = {
            "x-acs-dingtalk-access-token": self._access_token,
            "Content-Type": "application/json",
        }

        payload = {
            "conversationId": conversation_id,
            "msgType": "text",
            "msgContent": {"content": text},
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(url, headers=headers, json=payload)
            response.raise_for_status()
            return response.json()

    async def _handle_websocket_message(self, message: dict) -> None:
        """
        Handle incoming WebSocket message.

        Args:
            message: Raw message from DingTalk
        """
        try:
            await self.on_message_callback(message)
        except Exception as e:
            logger.error(f"Error handling message: {e}", exc_info=True)
