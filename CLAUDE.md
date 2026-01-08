# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A streaming AI chat application built with FastAPI (backend) and React (frontend), featuring real-time AI responses via Server-Sent Events (SSE). The app supports both async (`agent.arun`) and sync (`agent.run`) streaming modes for comparison.

**Core Architecture**: 3-layer separation
1. **Agno Agent Layer** (`backend/agent/`): AI streaming logic using Agno SDK with OpenRouter
2. **FastAPI Transport Layer** (`backend/api/`): HTTP endpoints and SSE streaming
3. **React UI Layer** (`frontend/src/`): EventSource consumption and markdown rendering

## Development Commands

### Backend (using uv)
```bash
cd backend

# Install dependencies and sync virtual environment (first time)
uv sync

# Run development server
uv run uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Run tests
uv run pytest

# Linting
uv run ruff check .

# Type checking
uv run mypy .

# Add a new dependency
uv add <package-name>

# Add a dev dependency
uv add --dev <package-name>
```

### Frontend
```bash
cd frontend

# Install dependencies (use legacy peer deps flag)
npm install --legacy-peer-deps

# Run development server
npm run dev

# Build for production
npm run build

# Run tests
npm test

# Linting
npm run lint
```

### Both Services (using Make)
```bash
# Install all dependencies
make install

# Run both backend and frontend
make dev

# Run all tests
make test

# Clean build artifacts
make clean
```

## Environment Configuration

Backend requires `backend/.env`:
```env
# Required
OPENROUTER_API_KEY=sk-or-v1-your-key-here
OPENROUTER_MODEL=z-ai/glm-4.7

# Optional
AGNO_PROVIDER=openrouter
AGNO_INSTRUCTIONS=Always respond in English only.
ALLOWED_ORIGINS=http://localhost:5173,http://localhost:3000
LOG_LEVEL=INFO
DEBUG_MODE=true
```

Frontend uses `frontend/.env` (optional, defaults to `http://localhost:8000`):
```env
VITE_API_URL=http://localhost:8000
```

## Code Architecture

### Backend Structure

- **`main.py`**: FastAPI app entry point, CORS configuration, router inclusion
- **`config.py`**: Pydantic BaseSettings for environment variables with auto-mapping from `OPENROUTER_*` to `AGNO_*`
- **`agent/agno_client.py`**: Global Agno Agent initialization with OpenRouter model and optional Linkup tools
- **`agent/streaming.py`**: Async streaming using `agent.arun()` with `RunEvent.run_content` filtering
- **`agent/sync_streaming.py`**: Sync streaming using `agent.run()` for comparison/testing
- **`api/routes.py`**: FastAPI routers for both async (`/api/chat`) and sync (`/api/chat-sync`) endpoints
- **`api/schemas.py`**: Pydantic models for request/response validation
- **`models/chat_run.py`**: In-memory session management (UUID-based run tracking)

**Key Streaming Flow**:
1. POST `/api/chat` → Creates run, returns `run_id` and stream URL
2. GET `/api/chat/{run_id}/stream` → SSE stream with format:
   - `data: {"chunk": "text"}` for content chunks
   - `event: done` with total_chunks count on completion
   - `event: error` on failures

### Frontend Structure

- **`main.tsx`**: React Router setup with routes at `/` (async), `/sync`, and `/async`
- **`hooks/useSSEChat.ts`**: Custom hook with reducer for EventSource management
- **`hooks/useSSEChatSync.ts`**: Sync variant for comparison
- **`types/chat.ts`**: TypeScript types for messages, SSE events, and state
- **`components/ChatMessage.tsx`**: Message rendering with `react-markdown` for markdown support
- **`contexts/ThemeContext.tsx`**: Theme state management

**Key State Management**:
- Reducer-based state in `useSSEChat` handles: `ADD_USER_MESSAGE`, `START_AI_MESSAGE`, `APPEND_CHUNK`, `COMPLETE_AI_MESSAGE`, `ERROR`
- EventSource lifecycle managed with `useRef` to prevent memory leaks
- Automatic cleanup on unmount and error conditions

### Dual Mode Operation

The app intentionally implements both async and sync modes for comparison:
- **Async** (`/api/chat`): Uses `agent.arun()` with async generator, proper async client
- **Sync** (`/api/chat-sync`): Uses `agent.run()` with sync generator wrapped in FastAPI response
- Both expose identical SSE interfaces for frontend comparison

### Tool Call Display (Planned Feature)

**Overview**: Display tool execution (e.g., web search) to users for transparency into AI reasoning process.

**Current State**: Tools are configured (`backend/agent/linkup_tools.py` with Linkup search) but tool events are filtered out in streaming. Only final responses reach the UI.

**Planned Implementation**:

1. **Backend Changes** (`backend/agent/streaming.py` and `sync_streaming.py`):
   - Stop filtering out `RunEvent.tool_call_started`, `RunEvent.tool_call_completed`, and `RunEvent.tool_call_error`
   - Extract tool name, input arguments, and output results
   - Format as new SSE event type: `event: tool_call`

2. **SSE Event Format** (to be added):
   ```
   event: tool_call
   data: {"tool_name": "search_web", "input": {"query": "..."}, "status": "started|completed|error", "result": "..."}
   ```

3. **Frontend Types** (`frontend/src/types/chat.ts`):
   - Add `ToolCallEvent` interface with `tool_name`, `input`, `status`, `result`
   - Extend `SSEEvent` union type to include tool calls

4. **Frontend Hook** (`frontend/src/hooks/useSSEChat.ts`):
   - Add handler for `event: tool_call` in EventSource
   - Create new reducer actions: `START_TOOL_CALL`, `COMPLETE_TOOL_CALL`, `TOOL_CALL_ERROR`
   - Store tool calls in state associated with the current AI message

5. **UI Component** (`frontend/src/components/ChatMessage.tsx`):
   - Add collapsible "Tool Calls" section (similar to existing "Thinking Process")
   - Display tool name, input parameters, and results
   - Style to distinguish from content and reasoning
   - Handle error states for failed tool calls

**Integration Points**:
- Modify `stream_intermediate_steps=True` processing in streaming.py:42-43
- Extend `ChatMessage` component's `Message` type to include `toolCalls` array
- Add CSS for tool call display in existing collapsible section style

**Dependencies**:
- Existing Linkup tool setup in `agno_client.py` (no changes needed)
- SSE infrastructure already supports custom event types
- Frontend collapsible UI pattern already established in ChatMessage

## Important Technical Details

### SSE Event Types
Frontend expects these SSE formats:
- Regular chunks: `data: {"chunk": "text"}\n\n`
- Completion: `event: done\ndata: {"total_chunks": N}\n\n`
- Errors: `event: error\ndata: {"error": "...", "code": "..."}\n\n`

### Agno Response Filtering
In `backend/agent/streaming.py`, only `RunEvent.run_content` events are yielded. Other events (metadata, status updates) are logged and skipped to prevent non-text content from reaching the UI.

### CORS Configuration
CORS origins are comma-separated in `ALLOWED_ORIGINS` env var and parsed via `settings.cors_origins` property in `config.py`.

### Python Version and Dependency Management
- This project uses `uv` for fast Python package management and virtual environment handling
- Backend uses `uv sync` which reads from `pyproject.toml` and `requirements.txt`
- No manual virtual environment activation needed - `uv run` handles this automatically

## Testing

- **Backend**: pytest with async support, httpx for testing FastAPI endpoints
- **Frontend**: Vitest with @testing-library for React component testing
- Both test suites run via `make test` or individually in their directories

## Common Patterns

- All async streaming uses `async for` with `AsyncGenerator`
- SSE generators yield formatted strings with proper `\n\n` terminators
- Frontend chunks are appended to the last AI message in the messages array
- Environment variable mapping happens in `config.py` `__init__` method
- Global `agno_client` instance in `agno_client.py` is reused across requests
