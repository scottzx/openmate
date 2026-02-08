"""DingTalk session mapping database model."""

from datetime import datetime

from sqlalchemy import DateTime, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from openmate.models.database import Base


class DingTalkSession(Base):
    """DingTalk conversation to Claude session mapping.

    Tracks which Claude session ID corresponds to each DingTalk conversation,
    enabling multi-turn conversations with context resumption.
    """

    __tablename__ = "dingtalk_sessions"

    conversation_id: Mapped[str] = mapped_column(
        String(100), primary_key=True
    )
    claude_session_id: Mapped[str] = mapped_column(
        String(100), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )
