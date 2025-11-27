# src.moon.config
"""
Task configuration for Pravaha application.
Defines the enums and TaskConfig protocol implementation.
"""
from enum import Enum
from typing import Type


class UtilsType(Enum):
    """Utility tasks - synchronous, non-streaming operations"""
    GET_VERSION = "get_version"
    HEALTH_CHECK = "health_check"
    GET_STATUS = "get_status"
    VALIDATE_CONFIG = "validate_config"


class ApplicationType(Enum):
    """Application tasks - streamable operations"""
    CHAT = "chat"
    SUMMARIZE = "summarize"
    GENERATE_CODE = "generate_code"
    TRANSLATE = "translate"


class ExecutionTarget(Enum):
    """Execution targets for task routing"""
    LOCAL = "local"
    CLOUD = "cloud"
    HYBRID = "hybrid"


class TaskConfig:
    """
    Implementation of TaskConfigProtocol.
    Exposes the three required enum types for Pravaha.
    """
    UtilsType: Type[Enum] = UtilsType
    ApplicationType: Type[Enum] = ApplicationType
    ExecutionTarget: Type[Enum] = ExecutionTarget
