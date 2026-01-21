"""API routes for conversation management"""
import json
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from api.conversation_schemas import (
    ConversationCreate,
    ConversationListItem,
    ConversationResponse,
    ConversationUpdate,
    ToolCallResponse,
)
from database import get_db_session
from services.conversation_service import ConversationService

router = APIRouter(prefix="/api/conversations", tags=["conversations"])


@router.post("", response_model=ConversationResponse, status_code=status.HTTP_201_CREATED)
async def create_conversation(
    conversation_data: ConversationCreate,
    session: AsyncSession = Depends(get_db_session)
):
    """
    Create a new conversation.

    Args:
        conversation_data: Optional title for the conversation
        session: Database session

    Returns:
        Created conversation with empty messages list
    """
    conversation = await ConversationService.create_conversation(
        session,
        title=conversation_data.title
    )
    await session.commit()
    await session.refresh(conversation)
    return conversation


@router.get("", response_model=List[ConversationListItem])
async def list_conversations(
    limit: int = 50,
    offset: int = 0,
    session: AsyncSession = Depends(get_db_session)
):
    """
    List all conversations.

    Args:
        limit: Maximum number of conversations to return
        offset: Number of conversations to skip
        session: Database session

    Returns:
        List of conversations with message counts
    """
    conversations = await ConversationService.list_conversations(
        session,
        limit=limit,
        offset=offset
    )

    # Enrich with message counts
    result = []
    for conv in conversations:
        message_count = await ConversationService.get_message_count(session, conv.id)
        result.append(ConversationListItem(
            id=conv.id,
            title=conv.title,
            created_at=conv.created_at,
            updated_at=conv.updated_at,
            message_count=message_count
        ))

    return result


@router.get("/{conversation_id}", response_model=ConversationResponse)
async def get_conversation(
    conversation_id: str,
    session: AsyncSession = Depends(get_db_session)
):
    """
    Get a conversation by ID with all messages.

    Args:
        conversation_id: Conversation UUID
        session: Database session

    Returns:
        Conversation with full message history

    Raises:
        HTTPException: If conversation not found
    """
    conversation = await ConversationService.get_conversation(session, conversation_id)

    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Conversation {conversation_id} not found"
        )

    return conversation


@router.put("/{conversation_id}", response_model=ConversationResponse)
async def update_conversation(
    conversation_id: str,
    update_data: ConversationUpdate,
    session: AsyncSession = Depends(get_db_session)
):
    """
    Update conversation title.

    Args:
        conversation_id: Conversation UUID
        update_data: New title
        session: Database session

    Returns:
        Updated conversation

    Raises:
        HTTPException: If conversation not found
    """
    conversation = await ConversationService.update_conversation(
        session,
        conversation_id,
        update_data
    )
    await session.commit()

    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Conversation {conversation_id} not found"
        )

    return conversation


@router.delete("/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_conversation(
    conversation_id: str,
    session: AsyncSession = Depends(get_db_session)
):
    """
    Delete a conversation and all its messages.

    Args:
        conversation_id: Conversation UUID
        session: Database session

    Raises:
        HTTPException: If conversation not found
    """
    deleted = await ConversationService.delete_conversation(session, conversation_id)
    await session.commit()

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Conversation {conversation_id} not found"
        )


@router.post(
    "/{conversation_id}/messages",
    response_model=ConversationResponse,
    status_code=status.HTTP_201_CREATED
)
async def add_message_to_conversation(
    conversation_id: str,
    sender: str,
    content: str | None = None,
    reasoning: str | None = None,
    tool_calls: list | None = None,
    run_id: str | None = None,
    session: AsyncSession = Depends(get_db_session)
):
    """
    Add a message to a conversation.

    This is primarily used internally by the chat endpoints.

    Args:
        conversation_id: Conversation UUID
        sender: Message sender ('user' or 'ai')
        content: Main message content
        reasoning: Thinking process content
        tool_calls: List of tool call data
        run_id: Associated run ID
        session: Database session

    Returns:
        Updated conversation with new message

    Raises:
        HTTPException: If conversation not found
    """
    try:
        await ConversationService.add_message(
            session,
            conversation_id,
            sender=sender,
            content=content,
            reasoning=reasoning,
            tool_calls=tool_calls,
            run_id=run_id
        )
        await session.commit()

        conversation = await ConversationService.get_conversation(session, conversation_id)
        return conversation

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
