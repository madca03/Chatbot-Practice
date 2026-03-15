# Streaming AI Chat — Project Guidelines

A monorepo with a FastAPI SSE backend and React frontend. The core pattern is **3-layer separation**: Agno Agent → FastAPI transport → React UI.

## Architecture

```
backend/
  main.py               # FastAPI entry point, CORS, lifespan DB init
  config.py             # Pydantic BaseSettings, env var mapping
  database.py           # SQLAlchemy async engine & session factory
  agent/
    agno_client.py      # Global Agno Agent singleton (reused across requests)
    streaming.py        # async stream via agent.arun() — primary path
    sync_streaming.py   # sync stream via agent.run() — comparison only
  api/
    routes.py           # POST /api/chat + GET /api/chat/{run_id}/stream
    conversation_routes.py
    schemas.py          # Pydantic request/response models
  models/               # SQLAlchemy ORM models
  services/             # Business logic (ConversationService, etc.)
frontend/src/
  hooks/useSSEChat.ts   # EventSource + reducer — primary SSE hook
  components/ChatMessage.tsx
  pages/                # App (async), SyncChat, AsyncChat
  contexts/ThemeContext.tsx
```

## Build & Test

```bash
# Backend (from backend/)
uv sync                                         # install / sync deps
uv run uvicorn main:app --reload --host 0.0.0.0 --port 8000
uv run pytest                                   # tests
uv run ruff check .                             # lint
uv run mypy .                                   # type check
uv add <pkg>                                    # add dependency

# Frontend (from frontend/)
npm install --legacy-peer-deps
npm run dev
npm test
npm run lint

# Both via Make (from root)
make dev      # runs backend + frontend
make test
make install
```

## Environment

`backend/.env` (required):
```
OPENROUTER_API_KEY=sk-or-v1-...
OPENROUTER_MODEL=z-ai/glm-4.7
ALLOWED_ORIGINS=http://localhost:5173,http://localhost:3000
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=...
POSTGRES_DB=chatbot_db
```
`OPENROUTER_API_KEY` → auto-mapped to `agno_api_key` in `config.py __init__`.

## Key Conventions

### SSE Event Format
The frontend (`useSSEChat.ts`) expects these exact formats — never change without updating both sides:
```
data: {"chunk": "text"}\n\n                      # content chunks
event: done\ndata: {"total_chunks": N}\n\n        # completion
event: error\ndata: {"error": "...", "code": "..."}\n\n
event: tool_call\ndata: {"tool_name": "...", "status": "started|completed|error", ...}\n\n
```

### Streaming Architecture
- **Async** (`/api/chat`): `agent.arun()` with `async for`, proper async generators
- **Sync** (`/api/chat-sync`): `agent.run()` wrapped in FastAPI `StreamingResponse`
- Both use `stream=True, stream_events=True, stream_intermediate_steps=True`
- Only yield `RunContentEvent` for content chunks; tool events are structured separately

### Frontend State
- `useSSEChat` uses a **reducer** (`ADD_USER_MESSAGE`, `START_AI_MESSAGE`, `APPEND_CHUNK`, `COMPLETE_AI_MESSAGE`, `ERROR`)
- EventSource lifecycle managed with `useRef` to prevent memory leaks
- Always clean up EventSource in `useEffect` return or on error

### Database
- SQLAlchemy **async** via `asyncpg` — use `AsyncSession` everywhere in routes
- Sessions injected via `Depends(get_db_session)` — never instantiate manually
- `sync_session_maker` only for background threads (e.g., sync streaming)
- `expire_on_commit=False` on session factory — access attributes after commit safely

### Python Conventions
- Python 3.11+, strict mypy, ruff with line-length 100
- All route handlers are `async def`; streaming generators use `AsyncGenerator`
- Log with module-level `logger = logging.getLogger(__name__)`
- Global `agno_client` singleton in `agno_client.py` — share across requests, never recreate per request

### Frontend Conventions
- TypeScript strict mode, Vite build
- SCSS for styles (`index.scss`, component-level)
- `react-markdown` for rendering AI content
- Collapsible sections pattern for reasoning/tool call UI (see `ChatMessage.tsx`)
- Pages at `/` (async), `/sync`, `/async`

## Common Pitfalls

- **CORS**: Origins come from `ALLOWED_ORIGINS` env var (comma-separated) → `settings.cors_origins`
- **npm install**: Always use `--legacy-peer-deps` flag
- **uv**: Never activate venv manually — use `uv run` for all commands
- **DB URL**: Password is URL-encoded via `quote_plus` in `config.py`; special characters in passwords work correctly
- **Conversation save failures**: Silently logged, never raise to client (non-critical path)
- **messageOrder**: Each tool event increments `messageOrder` to preserve ordering in UI
