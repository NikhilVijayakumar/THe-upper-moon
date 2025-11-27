# src.moon.test.test_config
"""
Test configuration - imports from shared config module.
This ensures tests use the same config as the actual application.
"""
from src.moon.config import UtilsType, ApplicationType, ExecutionTarget, TaskConfig

# Re-export for backward compatibility
__all__ = ['UtilsType', 'ApplicationType', 'ExecutionTarget', 'TaskConfig']
