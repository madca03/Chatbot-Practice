"""Data models for chat runs and in-memory storage"""
import uuid
from datetime import datetime, timezone
from typing import Dict, Literal, Optional
from pydantic import BaseModel, Field


class ChatRun(BaseModel):
    """Represents a single chat prompt-response interaction"""

    run_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    prompt: str = Field(..., min_length=1, max_length=2000)
    status: Literal["pending", "streaming", "completed", "error"] = "pending"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    error_message: Optional[str] = None
    conversation_id: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "run_id": "550e8400-e29b-41d4-a716-446655440000",
                "prompt": "What is the meaning of life?",
                "status": "pending",
                "created_at": "2025-12-26T10:30:00Z",
                "error_message": None,
                "conversation_id": "550e8400-e29b-41d4-a716-446655440001",
            }
        }


# In-memory storage for active runs
active_runs: Dict[str, ChatRun] = {}


def create_run(prompt: str, conversation_id: Optional[str] = None) -> ChatRun:
    """Create a new chat run and store it in memory"""
    run = ChatRun(prompt=prompt, conversation_id=conversation_id)
    active_runs[run.run_id] = run
    return run


def get_run(run_id: str) -> Optional[ChatRun]:
    """Retrieve a chat run by ID"""
    return active_runs.get(run_id)


def update_run_status(
    run_id: str,
    status: Literal["pending", "streaming", "completed", "error"],
    error_message: Optional[str] = None,
) -> Optional[ChatRun]:
    """Update the status of a chat run"""
    run = active_runs.get(run_id)
    if run:
        run.status = status
        if error_message:
            run.error_message = error_message
    return run
