"""Test script to verify PostgreSQL database connection"""
import asyncio
import logging
from sqlalchemy import text

from database import engine
from config import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


async def test_connection():
    """Test database connection"""
    logger.info("Testing database connection...")
    logger.info(f"Database URL: postgresql+asyncpg://{settings.postgres_user}:***@{settings.postgres_host}:{settings.postgres_port}/{settings.postgres_db}")

    try:
        async with engine.connect() as conn:
            result = await conn.execute(text("SELECT version()"))
            version = result.scalar()
            logger.info(f"✓ Successfully connected to PostgreSQL!")
            logger.info(f"  Version: {version}")

            # Test a simple query
            result = await conn.execute(text("SELECT 1 as test_value"))
            test_value = result.scalar()
            logger.info(f"✓ Test query successful: {test_value}")

        logger.info("✓ All database tests passed!")
        return True

    except Exception as e:
        logger.error(f"✗ Database connection failed: {e}")
        logger.error(f"  Please check:")
        logger.error(f"    1. PostgreSQL is running on {settings.postgres_host}:{settings.postgres_port}")
        logger.error(f"    2. Database '{settings.postgres_db}' exists")
        logger.error(f"    3. User '{settings.postgres_user}' has correct permissions")
        logger.error(f"    4. Password in .env file is correct")
        return False


if __name__ == "__main__":
    success = asyncio.run(test_connection())
    exit(0 if success else 1)
