"""API request and response schemas using Pydantic"""
from datetime import datetime
from pydantic import BaseModel, Field, field_validator


class ChatRequest(BaseModel):
    """Request schema for creating a new chat run"""

    prompt: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="User's prompt message (1-2000 characters)",
    )
    conversation_id: str | None = Field(
        None,
        description="Optional conversation ID to continue existing conversation",
    )

    @field_validator("prompt")
    @classmethod
    def validate_prompt_not_empty(cls, v: str) -> str:
        """Ensure prompt is not just whitespace"""
        if not v.strip():
            raise ValueError("Prompt cannot be empty or whitespace only")
        return v.strip()


class ChatResponse(BaseModel):
    """Response schema after creating a chat run"""

    run_id: str = Field(..., description="Unique run identifier (UUID)")
    stream_url: str = Field(..., description="SSE endpoint URL for streaming response")
    status: str = Field(..., description="Initial status (always 'pending')")
    created_at: datetime = Field(..., description="ISO 8601 timestamp of creation")
    conversation_id: str | None = Field(None, description="Conversation ID if part of a conversation")

    class Config:
        json_schema_extra = {
            "example": {
                "run_id": "550e8400-e29b-41d4-a716-446655440000",
                "stream_url": "/api/chat/550e8400-e29b-41d4-a716-446655440000/stream",
                "status": "pending",
                "created_at": "2025-12-26T10:30:00Z",
                "conversation_id": "550e8400-e29b-41d4-a716-446655440000",
            }
        }
