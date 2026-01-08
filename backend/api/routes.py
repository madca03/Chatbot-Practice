"""HTTP and SSE endpoints for streaming chat"""
import asyncio
import json
import logging
from typing import AsyncGenerator, Generator

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from api.schemas import ChatRequest, ChatResponse
from models.chat_run import create_run, get_run, update_run_status
from agent.streaming import stream_agno_response
from agent.sync_streaming import stream_agno_response_sync

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("", response_model=ChatResponse, status_code=201)
async def create_chat_run(request: ChatRequest) -> ChatResponse:
    """
    Create a new chat run and return streaming endpoint
    
    POST /api/chat
    Request: {"prompt": "What is the meaning of life?"}
    Response: {
        "run_id": "uuid",
        "stream_url": "/api/chat/{run_id}/stream",
        "status": "pending",
        "created_at": "2025-12-26T..."
    }
    """
    logger.info(f"Creating chat run with prompt length={len(request.prompt)}")
    
    # Create and store run
    run = create_run(prompt=request.prompt)
    
    # Build response
    response = ChatResponse(
        run_id=run.run_id,
        stream_url=f"/api/chat/{run.run_id}/stream",
        status=run.status,
        created_at=run.created_at,
    )
    
    logger.info(f"Created run_id={run.run_id}")
    return response


async def sse_event_generator(run_id: str) -> AsyncGenerator[str, None]:
    """
    Generate SSE-formatted events for a chat run

    SSE format:
        data: {"type": "reasoning" | "content", "text": "..."}\n\n
        event: done\ndata: {"total_chunks": 2}\n\n
    """
    run = get_run(run_id)
    if not run:
        # Send error event and stop
        error_data = json.dumps({"error": "Run not found", "code": "NOT_FOUND"})
        yield f"event: error\ndata: {error_data}\n\n"
        return

    try:
        # Update status to streaming
        update_run_status(run_id, "streaming")
        logger.info(f"Starting SSE stream for run_id={run_id}")

        chunk_count = 0

        # Stream chunks from Agno - now using async for
        async for chunk in stream_agno_response(run.prompt, run_id):
            chunk_count += 1
            chunk_data = json.dumps(chunk)
            yield f"data: {chunk_data}\n\n"

        # Mark run as completed
        update_run_status(run_id, "completed")

        # Send done event with total chunks
        done_data = json.dumps({"total_chunks": chunk_count})
        yield f"event: done\ndata: {done_data}\n\n"

        logger.info(f"SSE stream completed for run_id={run_id}, chunks={chunk_count}")

    except Exception as e:
        # Update run status to error
        error_msg = str(e)
        update_run_status(run_id, "error", error_message=error_msg)

        # Send error event
        error_data = json.dumps({"error": error_msg, "code": "STREAM_ERROR"})
        yield f"event: error\ndata: {error_data}\n\n"

        logger.error(f"SSE stream error for run_id={run_id}: {e}", exc_info=True)


@router.get("/{run_id}/stream")
async def stream_chat_response(run_id: str) -> StreamingResponse:
    """
    Stream AI response via Server-Sent Events (SSE)
    
    GET /api/chat/{run_id}/stream
    
    Response format (SSE):
        data: {"chunk": "Hello"}\n\n
        data: {"chunk": " World"}\n\n
        event: done\ndata: {"total_chunks": 2}\n\n
    
    Error format:
        event: error\ndata: {"error": "...", "code": "..."}\n\n
    """
    logger.info(f"Opening SSE stream for run_id={run_id}")
    
    return StreamingResponse(
        sse_event_generator(run_id),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",  # Disable nginx buffering
        },
    )


# Sync endpoints for comparison
sync_router = APIRouter(prefix="/api/chat-sync", tags=["chat-sync"])


@sync_router.post("", response_model=ChatResponse, status_code=201)
async def create_sync_chat_run(request: ChatRequest) -> ChatResponse:
    """
    Create a new sync chat run and return streaming endpoint
    
    POST /api/chat-sync
    Request: {"prompt": "What is the meaning of life?"}
    Response: {
        "run_id": "uuid",
        "stream_url": "/api/chat-sync/{run_id}/stream",
        "status": "pending",
        "created_at": "2025-12-26T..."
    }
    """
    logger.info(f"Creating SYNC chat run with prompt length={len(request.prompt)}")
    
    # Create and store run
    run = create_run(prompt=request.prompt)
    
    # Build response
    response = ChatResponse(
        run_id=run.run_id,
        stream_url=f"/api/chat-sync/{run.run_id}/stream",
        status=run.status,
        created_at=run.created_at,
    )
    
    logger.info(f"Created SYNC run_id={run.run_id}")
    return response


def sse_sync_event_generator(run_id: str) -> Generator[str, None]:
    """
    Generate SSE-formatted events for a sync chat run
    
    This uses agent.run() instead of agent.arun() for comparison.
    """
    run = get_run(run_id)
    if not run:
        # Send error event and stop
        error_data = json.dumps({"error": "Run not found", "code": "NOT_FOUND"})
        yield f"event: error\ndata: {error_data}\n\n"
        return
    
    try:
        # Update status to streaming
        update_run_status(run_id, "streaming")
        logger.info(f"Starting SSE SYNC stream for run_id={run_id}")
        
        chunk_count = 0
        
        # Stream chunks from Agno using sync version
        for chunk in stream_agno_response_sync(run.prompt, run_id):
            chunk_count += 1
            chunk_data = json.dumps(chunk)
            yield f"data: {chunk_data}\n\n"
        
        # Mark run as completed
        update_run_status(run_id, "completed")
        
        # Send done event with total chunks
        done_data = json.dumps({"total_chunks": chunk_count})
        yield f"event: done\ndata: {done_data}\n\n"
        
        logger.info(f"SSE SYNC stream completed for run_id={run_id}, chunks={chunk_count}")
        
    except Exception as e:
        # Update run status to error
        error_msg = str(e)
        update_run_status(run_id, "error", error_message=error_msg)
        
        # Send error event
        error_data = json.dumps({"error": error_msg, "code": "STREAM_ERROR"})
        yield f"event: error\ndata: {error_data}\n\n"
        
        logger.error(f"SSE SYNC stream error for run_id={run_id}: {e}", exc_info=True)


@sync_router.get("/{run_id}/stream")
async def stream_sync_chat_response(run_id: str) -> StreamingResponse:
    """
    Stream AI response via Server-Sent Events (SSE) - SYNC VERSION
    
    GET /api/chat-sync/{run_id}/stream
    
    This endpoint uses agent.run() instead of agent.arun() for comparison.
    
    Response format (SSE):
        data: {"chunk": "Hello"}\n\n
        data: {"chunk": " World"}\n\n
        event: done\ndata: {"total_chunks": 2}\n\n
    
    Error format:
        event: error\ndata: {"error": "...", "code": "..."}\n\n
    """
    logger.info(f"Opening SSE SYNC stream for run_id={run_id}")
    
    return StreamingResponse(
        sse_sync_event_generator(run_id),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",  # Disable nginx buffering
        },
    )