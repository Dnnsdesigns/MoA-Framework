"""
Registry system for the MoA framework.

Manages mappings between agent names, models, prompts, and validation schemas.
"""

from .agent_registry import AgentRegistry
from .model_registry import ModelRegistry
from .prompt_registry import PromptRegistry

__all__ = ["AgentRegistry", "ModelRegistry", "PromptRegistry"]