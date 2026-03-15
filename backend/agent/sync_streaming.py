"""Sync streaming wrapper for Agno agent responses"""
import logging
import os
from datetime import datetime
from typing import Generator, List, Any
from pathlib import Path

from agno.run.agent import (
    RunEvent,
    RunContentEvent,
    RunStartedEvent,
    ToolCallStartedEvent,
    ToolCallCompletedEvent,
    ToolCallErrorEvent
)
from agent.agno_client import agno_client

logger = logging.getLogger(__name__)


def stream_agno_response_sync(
    prompt: str,
    run_id: str,
) -> Generator[dict, None, None]:
    """
    Stream response chunks from Agno agent using sync run

    This uses agent.run() which creates a sync client.

    Args:
        prompt: User's input message
        run_id: Unique run identifier for logging

    Yields:
        dict: Response chunks with type and content fields
              {"type": "reasoning" | "content" | "tool_call" | "tool_reasoning", ..., "messageOrder": int}

    Raises:
        Exception: Re-raises any Agno errors with additional context
    """
    try:
        logger.info(f"Starting Agno SYNC stream for run_id={run_id}")
        message_order = 0
        active_tool_ids = set()  # Track active tool calls to separate tool reasoning

        chunks: List[dict] = []

        current_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        agent_prompt = (
            f"<request>\n"
            f"  <datetime>{current_datetime}</datetime>\n"
            f"  <message>{prompt}</message>\n"
            f"</request>"
        )

        # Use Agno's run method with stream=True parameter
        for chunk in agno_client.run(
            agent_prompt,
            stream=True,
            stream_events=True,
            stream_intermediate_steps=True,
            markdown=True
        ):
            # Store chunk with class name
            chunk_info = {
                "ClassName": chunk.__class__.__name__,
                "chunk": chunk
            }
            chunks.append(chunk_info)

            if isinstance(chunk, RunStartedEvent):
                logger.debug(f"run_id={run_id} run_started: {chunk}")
                yield {
                    "type": "run_started",
                    "messageOrder": message_order,
                }
                continue

            # Handle tool call events
            if isinstance(chunk, ToolCallStartedEvent):
                message_order += 1
                logger.debug(f"run_id={run_id} tool_started: {chunk}")

                tool_execution = getattr(chunk, "tool", None)
                tool_args = getattr(tool_execution, "tool_args", {})
                tool_name = getattr(tool_execution, "tool_name", None)
                tool_call_id = getattr(tool_execution, "tool_call_id", None)

                if tool_call_id:
                    active_tool_ids.add(tool_call_id)

                yield {
                    "type": "tool_call",
                    "status": "started",
                    "tool_name": tool_name,
                    "tool_id": tool_call_id,
                    "tool_args": tool_args,
                    "messageOrder": message_order,
                }
                continue

            if isinstance(chunk, ToolCallCompletedEvent):
                message_order += 1
                logger.debug(f"run_id={run_id} tool_completed: {chunk}")

                tool_execution = getattr(chunk, "tool", None)
                tool_args = getattr(tool_execution, "tool_args", {})
                tool_name = getattr(tool_execution, "tool_name", None)
                tool_call_id = getattr(tool_execution, "tool_call_id", None)
                tool_result = getattr(tool_execution, "result", None)

                if tool_call_id:
                    active_tool_ids.discard(tool_call_id)

                yield {
                    "type": "tool_call",
                    "status": "completed",
                    "tool_name": tool_name,
                    "tool_id": tool_call_id,
                    "result": tool_result,
                    "messageOrder": message_order,
                }
                continue

            if isinstance(chunk, ToolCallErrorEvent):
                message_order += 1
                logger.debug(f"run_id={run_id} tool_error: {chunk}")
                tool_call_id = getattr(chunk, 'tool_call_id', None)
                if tool_call_id:
                    active_tool_ids.discard(tool_call_id)

                yield {
                    "type": "tool_call",
                    "status": "error",
                    "tool_name": getattr(chunk, 'tool_name', 'unknown'),
                    "tool_id": tool_call_id,
                    "error": getattr(chunk, 'error', 'Unknown error'),
                    "messageOrder": message_order,
                }
                continue

            if isinstance(chunk, RunContentEvent):
                # Extract text content from Agno response events
                reasoning_text = chunk.reasoning_content if hasattr(chunk, 'reasoning_content') else None
                text = chunk.content if hasattr(chunk, 'content') else None

                if reasoning_text:
                    message_order += 1
                    logger.debug(f"run_id={run_id} reasoning_chunk_len={len(str(reasoning_text))}")

                    # If we have active tool calls, emit reasoning as tool_reasoning
                    # Otherwise, emit as regular reasoning
                    if active_tool_ids:
                        # Associate with the most recent active tool
                        active_tool_id = next(iter(active_tool_ids)) if active_tool_ids else None
                        yield {
                            "type": "tool_reasoning",
                            "text": str(reasoning_text),
                            "tool_id": active_tool_id,
                            "messageOrder": message_order,
                        }
                    else:
                        yield {
                            "type": "reasoning",
                            "text": str(reasoning_text),
                            "messageOrder": message_order
                        }

                if text:
                    message_order += 1
                    logger.debug(f"run_id={run_id} chunk_len={len(str(text))}")
                    yield {
                        "type": "content",
                        "text": str(text),
                        "messageOrder": message_order
                    }

                continue

        logger.info(f"Agno SYNC stream completed for run_id={run_id}")

        # Save chunks to file
        _save_chunks_to_file(chunks, run_id)

        return chunks

    except Exception as e:
        logger.error(f"Agno sync streaming error for run_id={run_id}: {e}", exc_info=True)
        raise Exception(f"AI streaming error: {str(e)}") from e


def _save_chunks_to_file(chunks: List[dict], run_id: str) -> None:
    """
    Save chunks to a timestamped file in the chunks directory

    Args:
        chunks: List of chunk dictionaries with ClassName and chunk data
        run_id: Run identifier for logging
    """
    try:
        # Create chunks directory if it doesn't exist
        chunks_dir = Path("chunks")
        chunks_dir.mkdir(exist_ok=True)

        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = chunks_dir / f"{timestamp}-chunk.txt"

        # Write chunks to file
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(f"Run ID: {run_id}\n")
            f.write(f"Timestamp: {timestamp}\n")
            f.write(f"Total Chunks: {len(chunks)}\n")
            f.write("=" * 80 + "\n\n")

            for idx, chunk_info in enumerate(chunks, 1):
                f.write(f"Chunk #{idx}\n")
                f.write(f"ClassName: {chunk_info['ClassName']}\n")
                f.write(f"Data: {chunk_info['chunk']}\n")
                f.write("-" * 80 + "\n\n")

        logger.info(f"Saved {len(chunks)} chunks to {filename}")

    except Exception as e:
        logger.error(f"Failed to save chunks to file: {e}", exc_info=True)