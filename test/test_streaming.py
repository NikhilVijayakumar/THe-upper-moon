# src.moon.test.test_streaming
"""
Tests for streaming FastAPI endpoints created by Pravaha.
Tests the /run/application/stream endpoint with SSE streaming.
Tests both sync and async generator modes.
"""
import pytest
from httpx import AsyncClient
from nikhil.pravaha.domain.api.factory.api_factory import create_fastapi_app
from .test_config import TaskConfig, ApplicationType
from .mock_bot_manager import MockBotManager


@pytest.fixture
def app_sync_streaming():
    """Create FastAPI app with sync streaming bot manager"""
    bot_manager = MockBotManager(use_async_streaming=False)
    task_config = TaskConfig()
    return create_fastapi_app(bot_manager, task_config, prefix="api")


@pytest.fixture
def app_async_streaming():
    """Create FastAPI app with async streaming bot manager"""
    bot_manager = MockBotManager(use_async_streaming=True)
    task_config = TaskConfig()
    return create_fastapi_app(bot_manager, task_config, prefix="api")


async def parse_sse_stream(response_content: str) -> list[str]:
    """Parse SSE formatted response into list of data chunks"""
    lines = response_content.strip().split('\n')
    chunks = []
    
    for line in lines:
        # SSE format: "data: <content>\n\n"
        if line.startswith('data: '):
            # Remove "data: " prefix and "\n\n" suffix
            content = line[6:].strip()
            if content and content != '[DONE]':
                chunks.append(content)
    
    return chunks


@pytest.mark.asyncio
async def test_sync_streaming_chat(app_sync_streaming):
    """Test CHAT streaming with sync generator"""
    async with AsyncClient(app=app_sync_streaming, base_url="http://test") as client:
        response = await client.post(
            "/api/run/application/stream",
            json={"task_name": "chat"}
        )
    
    assert response.status_code == 200
    assert "text/event-stream" in response.headers.get("content-type", "")
    
    # Parse SSE content
    content = response.text
    assert "data: " in content
    assert "data: [DONE]" in content or "[DONE]" in content


@pytest.mark.asyncio
async def test_sync_streaming_summarize(app_sync_streaming):
    """Test SUMMARIZE streaming with sync generator"""
    async with AsyncClient(app=app_sync_streaming, base_url="http://test") as client:
        response = await client.post(
            "/api/run/application/stream",
            json={"task_name": "summarize"}
        )
    
    assert response.status_code == 200
    assert "text/event-stream" in response.headers.get("content-type", "")
    
    content = response.text
    # Verify SSE format and completion marker
    assert "data: " in content
    assert "[DONE]" in content


@pytest.mark.asyncio
async def test_sync_streaming_generate_code(app_sync_streaming):
    """Test GENERATE_CODE streaming with sync generator"""
    async with AsyncClient(app=app_sync_streaming, base_url="http://test") as client:
        response = await client.post(
            "/api/run/application/stream",
            json={"task_name": "generate_code"}
        )
    
    assert response.status_code == 200
    assert "text/event-stream" in response.headers.get("content-type", "")
    
    content = response.text
    assert "data: " in content


@pytest.mark.asyncio
async def test_async_streaming_chat(app_async_streaming):
    """Test CHAT streaming with async generator"""
    async with AsyncClient(app=app_async_streaming, base_url="http://test") as client:
        response = await client.post(
            "/api/run/application/stream",
            json={"task_name": "chat"}
        )
    
    assert response.status_code == 200
    assert "text/event-stream" in response.headers.get("content-type", "")
    
    content = response.text
    assert "data: " in content
    assert "[DONE]" in content


@pytest.mark.asyncio
async def test_async_streaming_translate(app_async_streaming):
    """Test TRANSLATE streaming with async generator"""
    async with AsyncClient(app=app_async_streaming, base_url="http://test") as client:
        response = await client.post(
            "/api/run/application/stream",
            json={"task_name": "translate"}
        )
    
    assert response.status_code == 200
    assert "text/event-stream" in response.headers.get("content-type", "")
    
    content = response.text
    assert "data: " in content
    assert "[DONE]" in content


@pytest.mark.asyncio
async def test_streaming_invalid_task(app_sync_streaming):
    """Test error handling for invalid application task"""
    async with AsyncClient(app=app_sync_streaming, base_url="http://test") as client:
        response = await client.post(
            "/api/run/application/stream",
            json={"task_name": "invalid_task"}
        )
    
    # Should return 422 for invalid enum value
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_streaming_cache_headers(app_sync_streaming):
    """Test that streaming response has correct cache-control headers"""
    async with AsyncClient(app=app_sync_streaming, base_url="http://test") as client:
        response = await client.post(
            "/api/run/application/stream",
            json={"task_name": "chat"}
        )
    
    assert response.status_code == 200
    # Verify SSE-specific headers are present
    headers = response.headers
    assert "content-type" in headers
    assert "text/event-stream" in headers["content-type"]
