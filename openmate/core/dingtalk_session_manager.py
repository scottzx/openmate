"""DingTalk session management for conversation state tracking."""

from typing import AsyncGenerator

from openmate.models.dingtalk_session import DingTalkSession
from openmate.models.database import get_session
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


class DingTalkSessionManager:
    """Manage DingTalk conversation to Claude session mappings."""

    def __init__(self):
        """Initialize session manager."""
        self.db_session_factory = get_session

    async def get_session_id(self, conversation_id: str) -> str | None:
        """
        Get Claude session ID for a DingTalk conversation.

        Args:
            conversation_id: DingTalk conversation ID

        Returns:
            Claude session ID or None if not found
        """
        async with self.db_session_factory() as session:
            result = await session.execute(
                select(DingTalkSession).where(
                    DingTalkSession.conversation_id == conversation_id
                )
            )
            session_obj = result.scalar_one_or_none()
            return session_obj.claude_session_id if session_obj else None

    async def set_session_id(self, conversation_id: str, claude_session_id: str) -> None:
        """
        Save or update Claude session ID for a conversation.

        Args:
            conversation_id: DingTalk conversation ID
            claude_session_id: Claude session ID
        """
        async with self.db_session_factory() as session:
            result = await session.execute(
                select(DingTalkSession).where(
                    DingTalkSession.conversation_id == conversation_id
                )
            )
            session_obj = result.scalar_one_or_none()

            if session_obj:
                session_obj.claude_session_id = claude_session_id
            else:
                session_obj = DingTalkSession(
                    conversation_id=conversation_id,
                    claude_session_id=claude_session_id
                )
                session.add(session_obj)

            await session.commit()

    async def clear_session(self, conversation_id: str) -> bool:
        """
        Clear Claude session mapping for a conversation.

        Used by /clean command to start a fresh conversation.

        Args:
            conversation_id: DingTalk conversation ID

        Returns:
            True if session was cleared, False if not found
        """
        async with self.db_session_factory() as session:
            result = await session.execute(
                select(DingTalkSession).where(
                    DingTalkSession.conversation_id == conversation_id
                )
            )
            session_obj = result.scalar_one_or_none()

            if session_obj:
                await session.delete(session_obj)
                await session.commit()
                return True
            return False
