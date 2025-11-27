# src.moon.server
"""
FastAPI server application using Pravaha.
Demonstrates how to integrate Pravaha's API factory into a real application.
"""
import os
from nikhil.pravaha.domain.api.factory.api_factory import create_fastapi_app
from .bot_manager import BotManager
from .config import TaskConfig


def create_app():
    """
    Create and configure the FastAPI application.
    Uses Pravaha's factory to generate API endpoints.
    """
    bot_manager = BotManager()
    task_config = TaskConfig()
    
    # Create app with custom prefix
    app = create_fastapi_app(
        bot_manager=bot_manager,
        task_config=task_config,
        prefix="api"
    )
    
    return app


# Create the app instance
app = create_app()


if __name__ == "__main__":
    import uvicorn
    
    # Configuration from environment or defaults
    host = os.getenv("SERVER_HOST", "0.0.0.0")
    port = int(os.getenv("SERVER_PORT", "8000"))
    reload = os.getenv("SERVER_RELOAD", "true").lower() == "true"
    
    # Use localhost in display for clarity
    display_host = "localhost" if host == "0.0.0.0" else host
    
    print(f"🚀 Starting Pravaha server on {host}:{port}")
    print(f"📚 API docs available at http://{display_host}:{port}/docs")
    print(f"🏥 Health check at http://{display_host}:{port}/health")
    
    uvicorn.run(
        "src.moon.server:app",
        host=host,
        port=port,
        reload=reload
    )
