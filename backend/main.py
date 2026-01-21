"""FastAPI application entry point for streaming AI chat"""
import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from database import init_db, close_db
from api.routes import router as chat_router
from api.routes import sync_router
from api.conversation_routes import router as conversation_router


# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper()),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Manage application startup and shutdown"""
    logger.info("Starting streaming AI chat backend...")
    logger.info(f"CORS origins: {settings.cors_origins}")

    # Initialize database
    try:
        await init_db()
        logger.info("Database connection established")
    except Exception as e:
        logger.error(f"Failed to connect to database: {e}")
        raise

    yield

    # Close database connection
    try:
        await close_db()
    except Exception as e:
        logger.error(f"Error closing database: {e}")

    logger.info("Shutting down streaming AI chat backend...")


# Initialize FastAPI app
app = FastAPI(
    title="Streaming AI Chat API",
    description="Backend for streaming AI responses via SSE (Agno over SSE to React)",
    version="0.1.0",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Include routers
app.include_router(chat_router)
app.include_router(sync_router)
app.include_router(conversation_router)



@app.get("/health")
async def health_check() -> dict[str, str]:
    """Health check endpoint"""
    return {"status": "ok", "database": "connected"}


@app.get("/health/db")
async def db_health_check() -> dict[str, str]:
    """Database health check endpoint"""
    from database import engine
    from sqlalchemy import text

    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        return {"status": "ok", "database": "connected"}
    except Exception as e:
        return {"status": "error", "database": "disconnected", "error": str(e)}
