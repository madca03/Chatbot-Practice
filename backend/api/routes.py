"""HTTP and SSE endpoints for streaming chat"""
import asyncio
import json
import logging
from typing import AsyncGenerator, Generator

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from api.schemas import ChatRequest, ChatResponse
from database import get_db_session
from models.chat_run import create_run, get_run, update_run_status
from agent.streaming import stream_agno_response
from agent.sync_streaming import stream_agno_response_sync
from services.conversation_service import ConversationService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("", response_model=ChatResponse, status_code=201)
async def create_chat_run(
    request: ChatRequest,
    session: AsyncSession = Depends(get_db_session)
) -> ChatResponse:
    """
    Create a new chat run and return streaming endpoint

    POST /api/chat
    Request: {"prompt": "What is the meaning of life?", "conversation_id": "optional-uuid"}
    Response: {
        "run_id": "uuid",
        "stream_url": "/api/chat/{run_id}/stream",
        "status": "pending",
        "created_at": "2025-12-26T...",
        "conversation_id": "uuid"
    }
    """
    logger.info(f"Creating chat run with prompt length={len(request.prompt)}")

    # Create or get conversation
    conversation_id = request.conversation_id
    if conversation_id:
        # Verify conversation exists
        conversation = await ConversationService.get_conversation(session, conversation_id)
        if not conversation:
            raise HTTPException(status_code=404, detail=f"Conversation {conversation_id} not found")
    else:
        # Create new conversation
        conversation = await ConversationService.create_conversation(
            session,
            title=request.prompt[:50] + "..." if len(request.prompt) > 50 else request.prompt
        )
        conversation_id = conversation.id
        logger.info(f"Created new conversation_id={conversation_id}")

    # Create and store run
    run = create_run(prompt=request.prompt, conversation_id=conversation_id)

    # Save user message to conversation
    try:
        await ConversationService.add_message(
            session,
            conversation_id=conversation_id,
            sender="user",
            content=request.prompt,
            run_id=run.run_id
        )
        await session.commit()
    except Exception as e:
        logger.error(f"Failed to save user message: {e}")
        # Don't fail the request if conversation save fails

    # Build response
    response = ChatResponse(
        run_id=run.run_id,
        stream_url=f"/api/chat/{run.run_id}/stream",
        status=run.status,
        created_at=run.created_at,
        conversation_id=conversation_id,
    )

    logger.info(f"Created run_id={run.run_id} for conversation_id={conversation_id}")
    return response


async def sse_event_generator(
    run_id: str,
    conversation_id: str | None,
    session: AsyncSession
) -> AsyncGenerator[str, None]:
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
        logger.info(f"Starting SSE stream for run_id={run_id}, conversation_id={conversation_id}")

        chunk_count = 0

        # Accumulate response data for conversation saving
        accumulated_content = []
        accumulated_reasoning = []
        accumulated_tool_calls = {}  # Use dict to merge started/completed events by tool_id

        # Stream chunks from Agno - now using async for
        async for chunk in stream_agno_response(run.prompt, run_id):
            chunk_count += 1
            chunk_data = json.dumps(chunk)
            yield f"data: {chunk_data}\n\n"

            # Accumulate data for saving to conversation
            chunk_type = chunk.get("type")
            if chunk_type == "content":
                accumulated_content.append(chunk.get("text", ""))
            elif chunk_type == "reasoning":
                accumulated_reasoning.append(chunk.get("text", ""))
            elif chunk_type == "tool_call":
                # Merge tool calls by tool_id to avoid duplicate entries
                tool_id = chunk.get("tool_id")
                if tool_id:
                    if tool_id not in accumulated_tool_calls:
                        # First time seeing this tool call, store it
                        accumulated_tool_calls[tool_id] = chunk
                    else:
                        # Update existing tool call with result from completed event
                        existing = accumulated_tool_calls[tool_id]
                        if chunk.get("status") == "completed":
                            existing["status"] = "completed"
                            if chunk.get("result"):
                                existing["result"] = chunk["result"]
                        elif chunk.get("status") == "error":
                            existing["status"] = "error"
                            if chunk.get("error"):
                                existing["error"] = chunk["error"]

        # Mark run as completed
        update_run_status(run_id, "completed")

        # Send done event with total chunks
        done_data = json.dumps({"total_chunks": chunk_count})
        yield f"event: done\ndata: {done_data}\n\n"

        logger.info(f"SSE stream completed for run_id={run_id}, chunks={chunk_count}")

        # Save AI response to conversation (async, don't wait)
        if conversation_id:
            try:
                content = "".join(accumulated_content) if accumulated_content else None
                reasoning = "".join(accumulated_reasoning) if accumulated_reasoning else None
                # Convert dict of merged tool calls to list
                tool_calls = list(accumulated_tool_calls.values()) if accumulated_tool_calls else None

                await ConversationService.add_message(
                    session,
                    conversation_id=conversation_id,
                    sender="ai",
                    content=content,
                    reasoning=reasoning,
                    tool_calls=tool_calls,
                    run_id=run_id
                )
                await session.commit()
                logger.info(f"Saved AI response to conversation_id={conversation_id}")
            except Exception as e:
                logger.error(f"Failed to save AI message to conversation: {e}")
                # Don't fail the stream if conversation save fails

    except Exception as e:
        # Update run status to error
        error_msg = str(e)
        update_run_status(run_id, "error", error_message=error_msg)

        # Send error event
        error_data = json.dumps({"error": error_msg, "code": "STREAM_ERROR"})
        yield f"event: error\ndata: {error_data}\n\n"

        logger.error(f"SSE stream error for run_id={run_id}: {e}", exc_info=True)


@router.get("/{run_id}/stream")
async def stream_chat_response(
    run_id: str,
    conversation_id: str | None = None,
    session: AsyncSession = Depends(get_db_session)
) -> StreamingResponse:
    """
    Stream AI response via Server-Sent Events (SSE)

    GET /api/chat/{run_id}/stream?conversation_id=optional-uuid

    Response format (SSE):
        data: {"chunk": "Hello"}\n\n
        data: {"chunk": " World"}\n\n
        event: done\ndata: {"total_chunks": 2}\n\n

    Error format:
        event: error\ndata: {"error": "...", "code": "..."}\n\n
    """
    logger.info(f"Opening SSE stream for run_id={run_id}, conversation_id={conversation_id}")

    return StreamingResponse(
        sse_event_generator(run_id, conversation_id, session),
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
async def create_sync_chat_run(
    request: ChatRequest,
    session: AsyncSession = Depends(get_db_session)
) -> ChatResponse:
    """
    Create a new sync chat run and return streaming endpoint

    POST /api/chat-sync
    Request: {"prompt": "What is the meaning of life?", "conversation_id": "optional-uuid"}
    Response: {
        "run_id": "uuid",
        "stream_url": "/api/chat-sync/{run_id}/stream",
        "status": "pending",
        "created_at": "2025-12-26T...",
        "conversation_id": "uuid"
    }
    """
    logger.info(f"Creating SYNC chat run with prompt length={len(request.prompt)}")

    # Create or get conversation
    conversation_id = request.conversation_id
    if conversation_id:
        # Verify conversation exists
        conversation = await ConversationService.get_conversation(session, conversation_id)
        if not conversation:
            raise HTTPException(status_code=404, detail=f"Conversation {conversation_id} not found")
    else:
        # Create new conversation
        conversation = await ConversationService.create_conversation(
            session,
            title=request.prompt[:50] + "..." if len(request.prompt) > 50 else request.prompt
        )
        conversation_id = conversation.id
        logger.info(f"Created new conversation_id={conversation_id}")

    # Create and store run
    run = create_run(prompt=request.prompt, conversation_id=conversation_id)

    # Save user message to conversation
    try:
        await ConversationService.add_message(
            session,
            conversation_id=conversation_id,
            sender="user",
            content=request.prompt,
            run_id=run.run_id
        )
        await session.commit()
    except Exception as e:
        logger.error(f"Failed to save user message: {e}")
        # Don't fail the request if conversation save fails

    # Build response
    response = ChatResponse(
        run_id=run.run_id,
        stream_url=f"/api/chat-sync/{run.run_id}/stream",
        status=run.status,
        created_at=run.created_at,
        conversation_id=conversation_id,
    )

    logger.info(f"Created SYNC run_id={run.run_id} for conversation_id={conversation_id}")
    return response


def sse_sync_event_generator(run_id: str, session: AsyncSession) -> Generator[str, None]:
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
        full_response = ""
        reasoning_content = ""
        accumulated_tool_calls = {}  # Use dict to merge started/completed events by tool_id

        # Stream chunks from Agno using sync version
        for chunk in stream_agno_response_sync(run.prompt, run_id):
            chunk_count += 1
            chunk_data = json.dumps(chunk)
            yield f"data: {chunk_data}\n\n"

            # Collect response content for saving to database
            chunk_type = chunk.get("type")
            if chunk_type == "content":
                full_response += chunk.get("text", "")
            elif chunk_type == "reasoning":
                reasoning_content += chunk.get("text", "")
            elif chunk_type == "tool_call":
                # Merge tool calls by tool_id to avoid duplicate entries
                tool_id = chunk.get("tool_id")
                if tool_id:
                    if tool_id not in accumulated_tool_calls:
                        # First time seeing this tool call, store it
                        accumulated_tool_calls[tool_id] = chunk
                    else:
                        # Update existing tool call with result from completed event
                        existing = accumulated_tool_calls[tool_id]
                        if chunk.get("status") == "completed":
                            existing["status"] = "completed"
                            if chunk.get("result"):
                                existing["result"] = chunk["result"]
                        elif chunk.get("status") == "error":
                            existing["status"] = "error"
                            if chunk.get("error"):
                                existing["error"] = chunk["error"]

        # Save AI message to conversation
        try:
            # Get the run again to retrieve conversation_id
            run_data = get_run(run_id)
            if run_data and run_data.conversation_id:
                logger.info(f"Attempting to save AI response for conversation_id={run_data.conversation_id}")

                # Use synchronous database operations from a thread
                def save_ai_message_sync():
                    try:
                        from database import sync_engine
                        from models.conversation import ConversationMessage
                        import uuid
                        import json
                        from datetime import datetime, timezone

                        # Create a new sync database session
                        from sqlalchemy.orm import Session
                        with Session(sync_engine) as sync_session:
                            message = ConversationMessage(
                                id=str(uuid.uuid4()),
                                conversation_id=run_data.conversation_id,
                                run_id=run_id,
                                sender="ai",
                                content=full_response,
                                reasoning=reasoning_content if reasoning_content else None,
                                tool_calls=json.dumps(list(accumulated_tool_calls.values())) if accumulated_tool_calls else None,
                                timestamp=datetime.now(timezone.utc)
                            )
                            sync_session.add(message)
                            sync_session.commit()
                            logger.info(f"Successfully saved AI response for conversation_id={run_data.conversation_id}")
                    except Exception as e:
                        logger.error(f"Failed to save AI message in thread: {e}", exc_info=True)

                # Run in a separate thread to avoid blocking the stream
                import threading
                thread = threading.Thread(target=save_ai_message_sync, daemon=True)
                thread.start()

        except Exception as e:
            logger.error(f"Failed to save AI message (non-critical): {e}", exc_info=True)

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
async def stream_sync_chat_response(
    run_id: str,
    session: AsyncSession = Depends(get_db_session)
) -> StreamingResponse:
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
        sse_sync_event_generator(run_id, session),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",  # Disable nginx buffering
        },
    )