"""
Model Registry for the MoA framework.

Manages AI model configurations and access patterns.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum
import logging


class ModelType(Enum):
    """Types of AI models."""
    LANGUAGE_MODEL = "language_model"
    EMBEDDING_MODEL = "embedding_model"
    VISION_MODEL = "vision_model"
    AUDIO_MODEL = "audio_model"
    MULTIMODAL_MODEL = "multimodal_model"


@dataclass
class ModelConfig:
    """Configuration for an AI model."""
    model_id: str
    model_name: str
    model_type: ModelType
    provider: str  # e.g., "openai", "anthropic", "huggingface"
    api_endpoint: Optional[str] = None
    api_key_env_var: Optional[str] = None
    max_tokens: Optional[int] = None
    temperature: float = 0.7
    top_p: float = 1.0
    frequency_penalty: float = 0.0
    presence_penalty: float = 0.0
    context_window: Optional[int] = None
    cost_per_token: Optional[float] = None
    capabilities: List[str] = None
    limitations: List[str] = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.capabilities is None:
            self.capabilities = []
        if self.limitations is None:
            self.limitations = []
        if self.metadata is None:
            self.metadata = {}


class ModelRegistry:
    """
    Registry for managing AI model configurations and selection.
    
    Provides centralized management of available models and
    intelligent model selection for different tasks.
    """
    
    def __init__(self):
        self.models: Dict[str, ModelConfig] = {}
        self.agent_model_mappings: Dict[str, str] = {}  # agent_type -> preferred_model_id
        self.task_model_mappings: Dict[str, str] = {}   # task_type -> preferred_model_id
        self.logger = logging.getLogger("model_registry")
        
        # Initialize with default models
        self._register_default_models()
    
    def _register_default_models(self):
        """Register default model configurations."""
        default_models = [
            ModelConfig(
                model_id="gpt-4",
                model_name="GPT-4",
                model_type=ModelType.LANGUAGE_MODEL,
                provider="openai",
                api_endpoint="https://api.openai.com/v1/chat/completions",
                api_key_env_var="OPENAI_API_KEY",
                max_tokens=4096,
                context_window=8192,
                cost_per_token=0.00003,
                capabilities=["reasoning", "coding", "analysis", "creativity"],
                limitations=["knowledge_cutoff", "no_internet_access"]
            ),
            ModelConfig(
                model_id="gpt-3.5-turbo",
                model_name="GPT-3.5 Turbo",
                model_type=ModelType.LANGUAGE_MODEL,
                provider="openai",
                api_endpoint="https://api.openai.com/v1/chat/completions",
                api_key_env_var="OPENAI_API_KEY",
                max_tokens=4096,
                context_window=4096,
                cost_per_token=0.000002,
                capabilities=["general_chat", "basic_coding", "summarization"],
                limitations=["knowledge_cutoff", "less_reasoning_capability"]
            ),
            ModelConfig(
                model_id="claude-3-opus",
                model_name="Claude 3 Opus",
                model_type=ModelType.LANGUAGE_MODEL,
                provider="anthropic",
                api_endpoint="https://api.anthropic.com/v1/messages",
                api_key_env_var="ANTHROPIC_API_KEY",
                max_tokens=4096,
                context_window=200000,
                cost_per_token=0.000015,
                capabilities=["reasoning", "analysis", "long_context", "safety"],
                limitations=["knowledge_cutoff"]
            ),
            ModelConfig(
                model_id="text-embedding-ada-002",
                model_name="Ada Embeddings v2",
                model_type=ModelType.EMBEDDING_MODEL,
                provider="openai",
                api_endpoint="https://api.openai.com/v1/embeddings",
                api_key_env_var="OPENAI_API_KEY",
                context_window=8191,
                cost_per_token=0.0000001,
                capabilities=["semantic_search", "similarity", "clustering"],
                metadata={"embedding_dimensions": 1536}
            )
        ]
        
        for model_config in default_models:
            self.register_model(model_config)
        
        # Set up default agent-model mappings
        self.agent_model_mappings = {
            "architect": "gpt-4",
            "critic": "claude-3-opus",
            "reflector": "gpt-4",
            "frontend": "gpt-3.5-turbo",
            "backend": "gpt-4",
            "devops": "gpt-3.5-turbo",
            "qa": "gpt-3.5-turbo"
        }
    
    def register_model(self, model_config: ModelConfig):
        """Register a new model configuration."""
        self.models[model_config.model_id] = model_config
        self.logger.info(f"Registered model: {model_config.model_id}")
    
    def get_model(self, model_id: str) -> Optional[ModelConfig]:
        """Get a model configuration by ID."""
        return self.models.get(model_id)
    
    def list_models(self, model_type: Optional[ModelType] = None) -> List[ModelConfig]:
        """List all models, optionally filtered by type."""
        models = list(self.models.values())
        
        if model_type:
            models = [m for m in models if m.model_type == model_type]
        
        return models
    
    def get_model_for_agent(self, agent_type: str) -> Optional[ModelConfig]:
        """Get the preferred model for an agent type."""
        model_id = self.agent_model_mappings.get(agent_type)
        if model_id:
            return self.get_model(model_id)
        return None
    
    def set_agent_model(self, agent_type: str, model_id: str):
        """Set the preferred model for an agent type."""
        if model_id not in self.models:
            raise ValueError(f"Model {model_id} not found in registry")
        
        self.agent_model_mappings[agent_type] = model_id
        self.logger.info(f"Set model {model_id} for agent type {agent_type}")
    
    def get_model_for_task(self, task_type: str) -> Optional[ModelConfig]:
        """Get the preferred model for a task type."""
        model_id = self.task_model_mappings.get(task_type)
        if model_id:
            return self.get_model(model_id)
        return None
    
    def set_task_model(self, task_type: str, model_id: str):
        """Set the preferred model for a task type."""
        if model_id not in self.models:
            raise ValueError(f"Model {model_id} not found in registry")
        
        self.task_model_mappings[task_type] = model_id
        self.logger.info(f"Set model {model_id} for task type {task_type}")
    
    def recommend_model(
        self,
        requirements: Dict[str, Any],
        constraints: Optional[Dict[str, Any]] = None
    ) -> Optional[ModelConfig]:
        """
        Recommend a model based on requirements and constraints.
        
        Args:
            requirements: Required capabilities, performance needs, etc.
            constraints: Budget limits, latency requirements, etc.
            
        Returns:
            Recommended model configuration or None
        """
        candidates = list(self.models.values())
        
        # Filter by model type if specified
        if "model_type" in requirements:
            required_type = requirements["model_type"]
            candidates = [m for m in candidates if m.model_type == required_type]
        
        # Filter by required capabilities
        if "capabilities" in requirements:
            required_caps = set(requirements["capabilities"])
            candidates = [
                m for m in candidates
                if required_caps.issubset(set(m.capabilities))
            ]
        
        # Apply constraints
        if constraints:
            # Budget constraint
            if "max_cost_per_token" in constraints:
                max_cost = constraints["max_cost_per_token"]
                candidates = [
                    m for m in candidates
                    if m.cost_per_token is None or m.cost_per_token <= max_cost
                ]
            
            # Context window constraint
            if "min_context_window" in constraints:
                min_context = constraints["min_context_window"]
                candidates = [
                    m for m in candidates
                    if m.context_window is None or m.context_window >= min_context
                ]
        
        if not candidates:
            return None
        
        # Select best candidate (could implement more sophisticated scoring)
        # For now, prefer models with larger context windows and more capabilities
        def score_model(model: ModelConfig) -> float:
            score = 0.0
            
            # Context window score
            if model.context_window:
                score += min(model.context_window / 10000, 5.0)
            
            # Capability score
            score += len(model.capabilities) * 0.5
            
            # Cost efficiency (lower cost is better)
            if model.cost_per_token:
                score += max(0, 5.0 - model.cost_per_token * 100000)
            
            return score
        
        best_model = max(candidates, key=score_model)
        self.logger.info(f"Recommended model: {best_model.model_id}")
        return best_model
    
    def get_registry_stats(self) -> Dict[str, Any]:
        """Get registry statistics."""
        type_counts = {}
        provider_counts = {}
        
        for model in self.models.values():
            # Count by type
            model_type = model.model_type.value
            type_counts[model_type] = type_counts.get(model_type, 0) + 1
            
            # Count by provider
            provider = model.provider
            provider_counts[provider] = provider_counts.get(provider, 0) + 1
        
        return {
            "total_models": len(self.models),
            "models_by_type": type_counts,
            "models_by_provider": provider_counts,
            "agent_mappings": len(self.agent_model_mappings),
            "task_mappings": len(self.task_model_mappings)
        }