"""Pydantic schemas for conversation API"""
import json
from datetime import datetime
from typing import List, Optional, Any
from pydantic import BaseModel, Field, field_serializer, computed_field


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
    tool_calls_raw: Optional[str] = Field(None, alias="tool_calls")
    timestamp: datetime

    model_config = {
        "from_attributes": True,
        "populate_by_name": True
    }

    @computed_field  # type: ignore[misc]
    @property
    def tool_calls(self) -> Optional[List[ToolCallResponse]]:
        """Deserialize tool_calls from database JSON string to list"""
        if self.tool_calls_raw is None:
            return None
        try:
            tool_calls_data = json.loads(self.tool_calls_raw)
            # Convert to ToolCallResponse objects
            # Map the database field names to expected schema names
            result = []
            for tc in tool_calls_data:
                tool_call_dict = {
                    "id": tc.get("tool_id", ""),
                    "name": tc.get("tool_name", ""),
                    "status": tc.get("status", ""),
                    "input": tc.get("tool_args", {}),
                    "result": tc.get("result"),
                    "error": tc.get("error")
                }
                result.append(ToolCallResponse(**tool_call_dict))
            return result
        except (json.JSONDecodeError, TypeError, Exception):
            return None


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
