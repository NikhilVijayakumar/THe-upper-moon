# src.moon.test.test_non_streaming
"""
Tests for non-streaming FastAPI endpoints created by Pravaha.
Tests the /run/utility endpoint with various utility tasks.
"""
import pytest
from httpx import AsyncClient
from nikhil.pravaha.domain.api.factory.api_factory import create_fastapi_app
from .test_config import TaskConfig, UtilsType
from .mock_bot_manager import MockBotManager


@pytest.fixture
def app():
    """Create FastAPI app with mock bot manager"""
    bot_manager = MockBotManager(use_async_streaming=False)
    task_config = TaskConfig()
    return create_fastapi_app(bot_manager, task_config, prefix="api")


@pytest.mark.asyncio
async def test_utility_get_version(app):
    """Test GET_VERSION utility task"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            "/api/run/utility",
            json={"task_name": "get_version"}
        )
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert "result" in data
    assert data["result"]["version"] == "1.0.0"
    assert data["result"]["build"] == "20231127"


@pytest.mark.asyncio
async def test_utility_health_check(app):
    """Test HEALTH_CHECK utility task"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            "/api/run/utility",
            json={"task_name": "health_check"}
        )
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert data["result"]["status"] == "healthy"
    assert "uptime" in data["result"]


@pytest.mark.asyncio
async def test_utility_get_status(app):
    """Test GET_STATUS utility task"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            "/api/run/utility",
            json={"task_name": "get_status"}
        )
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert data["result"]["status"] == "running"
    assert data["result"]["tasks"] == 5


@pytest.mark.asyncio
async def test_utility_validate_config(app):
    """Test VALIDATE_CONFIG utility task"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            "/api/run/utility",
            json={"task_name": "validate_config"}
        )
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert data["result"]["valid"] is True
    assert data["result"]["errors"] == []


@pytest.mark.asyncio
async def test_utility_invalid_task(app):
    """Test error handling for invalid utility task"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            "/api/run/utility",
            json={"task_name": "invalid_task"}
        )
    
    # Should return 422 for invalid enum value
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_utility_missing_task_name(app):
    """Test error handling for missing task_name field"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            "/api/run/utility",
            json={}
        )
    
    # Should return 422 for validation error
    assert response.status_code == 422
