# src.moon.test.test_integration
"""
Integration tests for Pravaha FastAPI app.
Tests complete app creation, health endpoints, and enum endpoints.
"""
import pytest
from httpx import AsyncClient
from nikhil.pravaha.domain.api.factory.api_factory import create_fastapi_app
from .test_config import TaskConfig, UtilsType, ApplicationType, ExecutionTarget
from .mock_bot_manager import MockBotManager


@pytest.fixture
def app():
    """Create FastAPI app with mock bot manager"""
    bot_manager = MockBotManager(use_async_streaming=False)
    task_config = TaskConfig()
    return create_fastapi_app(bot_manager, task_config, prefix="api")


@pytest.mark.asyncio
async def test_health_endpoint(app):
    """Test the health check endpoint"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/health")
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"


@pytest.mark.asyncio
async def test_enum_util_types(app):
    """Test utility types enum endpoint"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/api/enums/util-types")
    
    assert response.status_code == 200
    data = response.json()
    
    # Verify all UtilsType values are present
    expected_values = [ut.value for ut in UtilsType]
    assert set(data) == set(expected_values)
    assert "get_version" in data
    assert "health_check" in data
    assert "get_status" in data
    assert "validate_config" in data


@pytest.mark.asyncio
async def test_enum_application_types(app):
    """Test application types enum endpoint"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/api/enums/application-types")
    
    assert response.status_code == 200
    data = response.json()
    
    # Verify all ApplicationType values are present
    expected_values = [at.value for at in ApplicationType]
    assert set(data) == set(expected_values)
    assert "chat" in data
    assert "summarize" in data
    assert "generate_code" in data
    assert "translate" in data


@pytest.mark.asyncio
async def test_enum_execution_targets(app):
    """Test execution targets enum endpoint"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/api/enums/execution-targets")
    
    assert response.status_code == 200
    data = response.json()
    
    # Verify all ExecutionTarget values are present
    expected_values = [et.value for et in ExecutionTarget]
    assert set(data) == set(expected_values)
    assert "local" in data
    assert "cloud" in data
    assert "hybrid" in data


@pytest.mark.asyncio
async def test_full_request_cycle_utility(app):
    """Test complete request cycle for utility endpoint"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        # First, get available utility types
        enum_response = await client.get("/api/enums/util-types")
        assert enum_response.status_code == 200
        util_types = enum_response.json()
        
        # Then execute a utility task
        execute_response = await client.post(
            "/api/run/utility",
            json={"task_name": util_types[0]}
        )
        assert execute_response.status_code == 200
        data = execute_response.json()
        assert data["status"] == "success"
        assert "result" in data


@pytest.mark.asyncio
async def test_full_request_cycle_streaming(app):
    """Test complete request cycle for streaming endpoint"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        # First, get available application types
        enum_response = await client.get("/api/enums/application-types")
        assert enum_response.status_code == 200
        app_types = enum_response.json()
        
        # Then execute a streaming task
        stream_response = await client.post(
            "/api/run/application/stream",
            json={"task_name": app_types[0]}
        )
        assert stream_response.status_code == 200
        assert "text/event-stream" in stream_response.headers.get("content-type", "")
        assert "[DONE]" in stream_response.text


@pytest.mark.asyncio
async def test_app_structure(app):
    """Test that app has correct structure and routes"""
    # Verify app is a FastAPI instance
    from fastapi import FastAPI
    assert isinstance(app, FastAPI)
    
    # Check that routes are registered
    routes = [route.path for route in app.routes]
    assert "/health" in routes
    assert "/api/run/utility" in routes
    assert "/api/run/application/stream" in routes
    assert "/api/enums/util-types" in routes
    assert "/api/enums/application-types" in routes
    assert "/api/enums/execution-targets" in routes
