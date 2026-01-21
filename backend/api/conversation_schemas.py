"""Pydantic schemas for conversation API"""
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class ToolCallResponse(BaseModel):
    """Tool call data structure for API responses"""
    id: str
    name: str
    status: str
    input: dict
    result: Optional[str] = None
    error: Optional[str] = None


class ConversationMessageResponse(BaseModel):
    """Message response schema"""
    id: str
    conversation_id: str
    run_id: Optional[str] = None
    sender: str
    content: Optional[str] = None
    reasoning: Optional[str] = None
    tool_calls: Optional[List[ToolCallResponse]] = None
    timestamp: datetime

    model_config = {
        "from_attributes": True
    }


class ConversationResponse(BaseModel):
    """Conversation response schema"""
    id: str
    title: str
    created_at: datetime
    updated_at: datetime
    messages: List[ConversationMessageResponse] = []

    model_config = {
        "from_attributes": True
    }


class ConversationListItem(BaseModel):
    """Conversation list item (without full message history)"""
    id: str
    title: str
    created_at: datetime
    updated_at: datetime
    message_count: int = 0

    model_config = {
        "from_attributes": True
    }


class ConversationCreate(BaseModel):
    """Schema for creating a new conversation"""
    title: Optional[str] = Field(None, description="Optional custom title")


class ConversationUpdate(BaseModel):
    """Schema for updating conversation title"""
    title: str = Field(..., description="New conversation title")
