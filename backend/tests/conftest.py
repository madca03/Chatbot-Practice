"""Test fixtures and configuration for pytest"""
import pytest
from fastapi.testclient import TestClient

from sample_app.backend.main import app


@pytest.fixture
def client():
    """Create a test client for the FastAPI app"""
    return TestClient(app)


@pytest.fixture
def mock_agno_stream():
    """Mock Agno streaming response"""
    async def stream():
        chunks = ["Hello", " ", "World", "!"]
        for chunk in chunks:
            yield chunk
    
    return stream
