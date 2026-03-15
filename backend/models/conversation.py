"""Database models for conversation history"""
import json
from datetime import datetime
from typing import Optional, List, Any

from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class Conversation(Base):
    """
    Conversation model representing a chat session.

    Attributes:
        id: Primary key
        title: Conversation title (auto-generated from first message)
        created_at: Timestamp when conversation was created
        updated_at: Timestamp when conversation was last updated
        messages: List of messages in this conversation
    """
    __tablename__ = "conversations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False, default="New Conversation")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    # Relationship to messages
    messages: Mapped[list["ConversationMessage"]] = relationship(
        "ConversationMessage",
        back_populates="conversation",
        cascade="all, delete-orphan",
        order_by="ConversationMessage.timestamp"
    )


class ConversationMessage(Base):
    """
    Message model representing individual messages within a conversation.

    Attributes:
        id: Primary key
        conversation_id: Foreign key to conversations table
        run_id: Associated run ID from chat_run.py
        sender: Message sender ('user' or 'ai')
        content: Main message content
        reasoning: Thinking process/reasoning content (for AI messages)
        tool_calls: JSON string of tool call data
        timestamp: Timestamp when message was created
        conversation: Parent conversation relationship
    """
    __tablename__ = "conversation_messages"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    conversation_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("conversations.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    run_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True, index=True)
    sender: Mapped[str] = mapped_column(String(10), nullable=False)  # 'user' or 'ai'
    content: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    reasoning: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    tool_calls: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON string
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # Relationship to conversation
    conversation: Mapped["Conversation"] = relationship(
        "Conversation",
        back_populates="messages"
    )

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    @property
    def tool_calls_list(self) -> Optional[List[dict]]:
        """Deserialize tool_calls JSON string to list"""
        if self.tool_calls is None:
            return None
        try:
            return json.loads(self.tool_calls)
        except (json.JSONDecodeError, TypeError):
            return None

    # Expose tool_calls_list as an attribute for Pydantic serialization
    def __getattr__(self, name):
        if name == "tool_calls_attribute":
            return self.tool_calls_list
        raise AttributeError(f"'{type(self).__name__}' object has no attribute '{name}'")
