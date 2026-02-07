"""WebSocket connection manager and routes."""

import asyncio
from datetime import datetime
from typing import Set

from fastapi import WebSocket, WebSocketDisconnect, status

from openmate.utils.logger import get_logger

logger = get_logger(__name__)


class ConnectionManager:
    """Manage WebSocket connections for real-time log streaming."""

    def __init__(self):
        """Initialize connection manager."""
        # Map: execution_id -> Set of WebSocket connections
        self.active_connections: dict[str, Set[WebSocket]] = {}
        # Map: websocket -> execution_id (for cleanup)
        self.connection_subscriptions: dict[WebSocket, str] = {}

    async def connect(self, websocket: WebSocket, execution_id: str) -> None:
        """
        Accept a WebSocket connection.

        Args:
            websocket: WebSocket connection
            execution_id: Execution ID to subscribe to
        """
        await websocket.accept()

        if execution_id not in self.active_connections:
            self.active_connections[execution_id] = set()

        self.active_connections[execution_id].add(websocket)
        self.connection_subscriptions[websocket] = execution_id

        logger.debug(
            f"WebSocket connected for execution {execution_id}",
            extra={"execution_id": execution_id},
        )

        # Send welcome message
        await websocket.send_json(
            {
                "type": "connected",
                "execution_id": execution_id,
                "timestamp": datetime.utcnow().isoformat(),
            }
        )

    async def disconnect(self, websocket: WebSocket) -> None:
        """
        Handle WebSocket disconnection.

        Args:
            websocket: WebSocket connection
        """
        execution_id = self.connection_subscriptions.pop(websocket, None)

        if execution_id and execution_id in self.active_connections:
            self.active_connections[execution_id].discard(websocket)

            # Cleanup empty sets
            if not self.active_connections[execution_id]:
                del self.active_connections[execution_id]

        logger.debug(f"WebSocket disconnected", extra={"execution_id": execution_id})

    async def send_log(
        self, execution_id: str, log_line: str, stream_type: str = "stdout"
    ) -> None:
        """
        Send log line to all subscribers of an execution.

        Args:
            execution_id: Execution ID
            log_line: Log line to send
            stream_type: Stream type (stdout or stderr)
        """
        if execution_id not in self.active_connections:
            return

        dead_connections = set()

        for websocket in self.active_connections[execution_id]:
            try:
                await websocket.send_json(
                    {
                        "type": "log",
                        "execution_id": execution_id,
                        "data": log_line,
                        "stream_type": stream_type,
                        "timestamp": datetime.utcnow().isoformat(),
                    }
                )
            except Exception:
                dead_connections.add(websocket)

        # Cleanup dead connections
        for ws in dead_connections:
            await self.disconnect(ws)

    async def broadcast(self, execution_id: str, message: dict) -> None:
        """
        Broadcast message to all subscribers of an execution.

        Args:
            execution_id: Execution ID
            message: Message to broadcast
        """
        if execution_id not in self.active_connections:
            return

        dead_connections = set()

        for websocket in self.active_connections[execution_id]:
            try:
                await websocket.send_json(
                    {
                        **message,
                        "execution_id": execution_id,
                        "timestamp": datetime.utcnow().isoformat(),
                    }
                )
            except Exception:
                dead_connections.add(websocket)

        # Cleanup dead connections
        for ws in dead_connections:
            await self.disconnect(ws)

    def get_connection_count(self, execution_id: str | None = None) -> int:
        """
        Get number of active connections.

        Args:
            execution_id: Optional execution ID to filter by

        Returns:
            Number of connections
        """
        if execution_id:
            return len(self.active_connections.get(execution_id, set()))
        return sum(len(conns) for conns in self.active_connections.values())


# Global connection manager
manager = ConnectionManager()


async def websocket_endpoint(websocket: WebSocket, execution_id: str):
    """
    WebSocket endpoint for execution log streaming.

    Args:
        websocket: WebSocket connection
        execution_id: Execution ID to stream logs for
    """
    await manager.connect(websocket, execution_id)

    try:
        # Keep connection alive and handle incoming messages
        while True:
            data = await websocket.receive_text()

            # Handle ping/heartbeat
            if data == "ping":
                await websocket.send_json({"type": "pong"})

    except WebSocketDisconnect:
        await manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}", exc_info=True)
        await manager.disconnect(websocket)
