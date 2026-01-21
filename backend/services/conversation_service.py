"""Service layer for conversation management"""
import json
import uuid
from datetime import datetime
from typing import List, Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from api.conversation_schemas import ConversationCreate, ConversationUpdate
from models.conversation import Conversation, ConversationMessage


class ConversationService:
    """Service for managing conversations and messages"""

    @staticmethod
    async def create_conversation(
        session: AsyncSession,
        title: Optional[str] = None
    ) -> Conversation:
        """
        Create a new conversation.

        Args:
            session: Database session
            title: Optional custom title (defaults to "New Conversation")

        Returns:
            Created conversation
        """
        conversation = Conversation(
            id=str(uuid.uuid4()),
            title=title or "New Conversation"
        )
        session.add(conversation)
        await session.flush()
        return conversation

    @staticmethod
    async def get_conversation(
        session: AsyncSession,
        conversation_id: str
    ) -> Optional[Conversation]:
        """
        Get a conversation by ID with all messages.

        Args:
            session: Database session
            conversation_id: Conversation UUID

        Returns:
            Conversation if found, None otherwise
        """
        result = await session.execute(
            select(Conversation)
            .options(selectinload(Conversation.messages))
            .where(Conversation.id == conversation_id)
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def list_conversations(
        session: AsyncSession,
        limit: int = 50,
        offset: int = 0
    ) -> List[Conversation]:
        """
        List all conversations ordered by updated_at DESC.

        Args:
            session: Database session
            limit: Maximum number of conversations to return
            offset: Number of conversations to skip

        Returns:
            List of conversations
        """
        result = await session.execute(
            select(Conversation)
            .order_by(Conversation.updated_at.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(result.scalars().all())

    @staticmethod
    async def update_conversation(
        session: AsyncSession,
        conversation_id: str,
        update_data: ConversationUpdate
    ) -> Optional[Conversation]:
        """
        Update conversation title.

        Args:
            session: Database session
            conversation_id: Conversation UUID
            update_data: Update data (title)

        Returns:
            Updated conversation if found, None otherwise
        """
        conversation = await ConversationService.get_conversation(session, conversation_id)
        if not conversation:
            return None

        conversation.title = update_data.title
        await session.flush()
        return conversation

    @staticmethod
    async def delete_conversation(
        session: AsyncSession,
        conversation_id: str
    ) -> bool:
        """
        Delete a conversation and all its messages.

        Args:
            session: Database session
            conversation_id: Conversation UUID

        Returns:
            True if deleted, False if not found
        """
        conversation = await ConversationService.get_conversation(session, conversation_id)
        if not conversation:
            return False

        await session.delete(conversation)
        await session.flush()
        return True

    @staticmethod
    async def add_message(
        session: AsyncSession,
        conversation_id: str,
        sender: str,
        content: Optional[str] = None,
        reasoning: Optional[str] = None,
        tool_calls: Optional[list] = None,
        run_id: Optional[str] = None
    ) -> ConversationMessage:
        """
        Add a message to a conversation.

        Args:
            session: Database session
            conversation_id: Conversation UUID
            sender: Message sender ('user' or 'ai')
            content: Main message content
            reasoning: Thinking process content
            tool_calls: List of tool call data
            run_id: Associated run ID

        Returns:
            Created message

        Raises:
            ValueError: If conversation not found
        """
        conversation = await ConversationService.get_conversation(session, conversation_id)
        if not conversation:
            raise ValueError(f"Conversation {conversation_id} not found")

        message = ConversationMessage(
            id=str(uuid.uuid4()),
            conversation_id=conversation_id,
            run_id=run_id,
            sender=sender,
            content=content,
            reasoning=reasoning,
            tool_calls=json.dumps(tool_calls) if tool_calls else None
        )
        session.add(message)

        # Update conversation's updated_at timestamp
        conversation.updated_at = datetime.utcnow()

        await session.flush()
        return message

    @staticmethod
    async def get_message_count(
        session: AsyncSession,
        conversation_id: str
    ) -> int:
        """
        Get the number of messages in a conversation.

        Args:
            session: Database session
            conversation_id: Conversation UUID

        Returns:
            Number of messages
        """
        result = await session.execute(
            select(func.count())
            .select_from(ConversationMessage)
            .where(ConversationMessage.conversation_id == conversation_id)
        )
        return result.scalar() or 0
