# src.moon.test.mock_bot_manager
"""
Mock Bot Manager implementation for Pravaha testing.
Provides both synchronous and streaming (sync/async) responses.
"""
import asyncio
from typing import Any, Union, Iterable, AsyncIterable
from src.moon.config import UtilsType, ApplicationType


class MockBotManager:
    """
    Mock implementation of BotManagerProtocol for testing.
    Supports both sync and async streaming modes.
    """
    
    def __init__(self, use_async_streaming: bool = False):
        """
        Args:
            use_async_streaming: If True, stream_run returns async generator.
                               If False, stream_run returns sync generator.
        """
        self.use_async_streaming = use_async_streaming
    
    def run(self, utility_task: UtilsType) -> Any:
        """
        Synchronous execution of utility tasks.
        Returns mock data based on task type.
        """
        responses = {
            UtilsType.GET_VERSION: {"version": "1.0.0", "build": "20231127"},
            UtilsType.HEALTH_CHECK: {"status": "healthy", "uptime": 12345},
            UtilsType.GET_STATUS: {"status": "running", "tasks": 5},
            UtilsType.VALIDATE_CONFIG: {"valid": True, "errors": []},
        }
        
        if utility_task not in responses:
            raise ValueError(f"Unknown utility task: {utility_task}")
        
        return responses[utility_task]
    
    def stream_run(self, application_task: ApplicationType) -> Union[Iterable[str], AsyncIterable[str]]:
        """
        Streaming execution of application tasks.
        Returns either sync or async generator based on configuration.
        """
        if self.use_async_streaming:
            return self._async_stream(application_task)
        else:
            return self._sync_stream(application_task)
    
    def _sync_stream(self, task: ApplicationType) -> Iterable[str]:
        """Synchronous generator for streaming responses"""
        mock_responses = {
            ApplicationType.CHAT: ["Hello", " there!", " How", " can", " I", " help", " you?"],
            ApplicationType.SUMMARIZE: ["Summary:", " This", " is", " a", " test", " summary."],
            ApplicationType.GENERATE_CODE: ["def", " test():", "\n    ", "pass"],
            ApplicationType.TRANSLATE: ["Bonjour", " tout", " le", " monde!"],
        }
        
        if task not in mock_responses:
            raise ValueError(f"Unknown application task: {task}")
        
        for chunk in mock_responses[task]:
            yield chunk
    
    async def _async_stream(self, task: ApplicationType) -> AsyncIterable[str]:
        """Asynchronous generator for streaming responses"""
        mock_responses = {
            ApplicationType.CHAT: ["Hello", " there!", " How", " can", " I", " help", " you?"],
            ApplicationType.SUMMARIZE: ["Summary:", " This", " is", " a", " test", " summary."],
            ApplicationType.GENERATE_CODE: ["def", " test():", "\n    ", "pass"],
            ApplicationType.TRANSLATE: ["Bonjour", " tout", " le", " monde!"],
        }
        
        if task not in mock_responses:
            raise ValueError(f"Unknown application task: {task}")
        
        for chunk in mock_responses[task]:
            # Simulate async delay
            await asyncio.sleep(0.01)
            yield chunk
