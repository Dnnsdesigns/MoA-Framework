"""
Prompt Registry for the MoA framework.

Manages prompt templates, versions, and selection strategies.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
import logging

from ..utils.prompt_loader import PromptLoader


class PromptType(Enum):
    """Types of prompts in the system."""
    SYSTEM_PROMPT = "system_prompt"
    TASK_PROMPT = "task_prompt"
    CRITIQUE_PROMPT = "critique_prompt"
    REFLECTION_PROMPT = "reflection_prompt"
    INSTRUCTION_PROMPT = "instruction_prompt"


@dataclass
class PromptTemplate:
    """A prompt template with metadata."""
    prompt_id: str
    name: str
    prompt_type: PromptType
    agent_type: str
    content: str
    version: str = "1.0"
    description: str = ""
    variables: List[str] = None
    created_at: datetime = None
    updated_at: datetime = None
    usage_count: int = 0
    effectiveness_score: float = 0.0
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.variables is None:
            self.variables = []
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.updated_at is None:
            self.updated_at = datetime.now()
        if self.metadata is None:
            self.metadata = {}


class PromptRegistry:
    """
    Registry for managing prompt templates and selection.
    
    Provides centralized management of prompts with versioning,
    A/B testing, and effectiveness tracking.
    """
    
    def __init__(self, prompts_dir: str = None):
        self.prompts: Dict[str, PromptTemplate] = {}
        self.agent_prompt_mappings: Dict[str, str] = {}  # agent_type -> default_prompt_id
        self.prompt_versions: Dict[str, List[str]] = {}  # base_prompt_id -> version_list
        self.prompt_loader = PromptLoader(prompts_dir)
        self.logger = logging.getLogger("prompt_registry")
        
        # Performance tracking
        self.usage_stats: Dict[str, Dict[str, Any]] = {}
        
        # Load default prompts
        self._load_default_prompts()
    
    def _load_default_prompts(self):
        """Load default prompts from files."""
        available_prompts = self.prompt_loader.list_available_prompts()
        
        for agent_type in available_prompts:
            prompt_content = self.prompt_loader.load_prompt(agent_type)
            if prompt_content:
                prompt_template = PromptTemplate(
                    prompt_id=f"{agent_type}_system_v1",
                    name=f"{agent_type.title()} System Prompt",
                    prompt_type=PromptType.SYSTEM_PROMPT,
                    agent_type=agent_type,
                    content=prompt_content,
                    version="1.0",
                    description=f"Default system prompt for {agent_type} agent"
                )
                
                self.register_prompt(prompt_template)
                self.set_agent_default_prompt(agent_type, prompt_template.prompt_id)
    
    def register_prompt(self, prompt_template: PromptTemplate):
        """Register a new prompt template."""
        self.prompts[prompt_template.prompt_id] = prompt_template
        
        # Track versions
        base_id = self._get_base_prompt_id(prompt_template.prompt_id)
        if base_id not in self.prompt_versions:
            self.prompt_versions[base_id] = []
        
        if prompt_template.prompt_id not in self.prompt_versions[base_id]:
            self.prompt_versions[base_id].append(prompt_template.prompt_id)
        
        self.logger.info(f"Registered prompt: {prompt_template.prompt_id}")
    
    def get_prompt(self, prompt_id: str) -> Optional[PromptTemplate]:
        """Get a prompt template by ID."""
        return self.prompts.get(prompt_id)
    
    def get_prompt_for_agent(self, agent_type: str) -> Optional[PromptTemplate]:
        """Get the default prompt for an agent type."""
        prompt_id = self.agent_prompt_mappings.get(agent_type)
        if prompt_id:
            return self.get_prompt(prompt_id)
        return None
    
    def set_agent_default_prompt(self, agent_type: str, prompt_id: str):
        """Set the default prompt for an agent type."""
        if prompt_id not in self.prompts:
            raise ValueError(f"Prompt {prompt_id} not found in registry")
        
        self.agent_prompt_mappings[agent_type] = prompt_id
        self.logger.info(f"Set default prompt {prompt_id} for agent type {agent_type}")
    
    def list_prompts(
        self,
        agent_type: Optional[str] = None,
        prompt_type: Optional[PromptType] = None
    ) -> List[PromptTemplate]:
        """List prompts with optional filtering."""
        prompts = list(self.prompts.values())
        
        if agent_type:
            prompts = [p for p in prompts if p.agent_type == agent_type]
        
        if prompt_type:
            prompts = [p for p in prompts if p.prompt_type == prompt_type]
        
        return prompts
    
    def create_prompt_version(
        self,
        base_prompt_id: str,
        new_content: str,
        version: str,
        description: str = ""
    ) -> PromptTemplate:
        """Create a new version of an existing prompt."""
        base_prompt = self.get_prompt(base_prompt_id)
        if not base_prompt:
            raise ValueError(f"Base prompt {base_prompt_id} not found")
        
        # Generate new prompt ID
        base_id = self._get_base_prompt_id(base_prompt_id)
        new_prompt_id = f"{base_id}_v{version}"
        
        # Create new prompt template
        new_prompt = PromptTemplate(
            prompt_id=new_prompt_id,
            name=f"{base_prompt.name} v{version}",
            prompt_type=base_prompt.prompt_type,
            agent_type=base_prompt.agent_type,
            content=new_content,
            version=version,
            description=description or f"Version {version} of {base_prompt.name}",
            variables=base_prompt.variables.copy(),
            metadata=base_prompt.metadata.copy()
        )
        
        self.register_prompt(new_prompt)
        return new_prompt
    
    def get_prompt_versions(self, base_prompt_id: str) -> List[PromptTemplate]:
        """Get all versions of a prompt."""
        base_id = self._get_base_prompt_id(base_prompt_id)
        version_ids = self.prompt_versions.get(base_id, [])
        
        return [self.prompts[vid] for vid in version_ids if vid in self.prompts]
    
    def get_best_prompt(
        self,
        agent_type: str,
        criteria: str = "effectiveness"
    ) -> Optional[PromptTemplate]:
        """
        Get the best performing prompt for an agent type.
        
        Args:
            agent_type: The agent type
            criteria: Selection criteria ("effectiveness", "usage", "recent")
            
        Returns:
            Best performing prompt template
        """
        candidates = self.list_prompts(agent_type=agent_type)
        
        if not candidates:
            return None
        
        if criteria == "effectiveness":
            return max(candidates, key=lambda p: p.effectiveness_score)
        elif criteria == "usage":
            return max(candidates, key=lambda p: p.usage_count)
        elif criteria == "recent":
            return max(candidates, key=lambda p: p.updated_at)
        else:
            # Default to effectiveness
            return max(candidates, key=lambda p: p.effectiveness_score)
    
    def render_prompt(
        self,
        prompt_id: str,
        variables: Optional[Dict[str, Any]] = None
    ) -> Optional[str]:
        """
        Render a prompt template with variables.
        
        Args:
            prompt_id: The prompt template ID
            variables: Variables to substitute in the template
            
        Returns:
            Rendered prompt string
        """
        prompt_template = self.get_prompt(prompt_id)
        if not prompt_template:
            return None
        
        # Track usage
        self.record_prompt_usage(prompt_id)
        
        if variables:
            return self.prompt_loader.substitute_template_vars(
                prompt_template.content,
                variables
            )
        
        return prompt_template.content
    
    def record_prompt_usage(
        self,
        prompt_id: str,
        success: bool = True,
        response_quality: Optional[float] = None
    ):
        """Record usage statistics for a prompt."""
        prompt = self.get_prompt(prompt_id)
        if not prompt:
            return
        
        # Update usage count
        prompt.usage_count += 1
        prompt.updated_at = datetime.now()
        
        # Update usage statistics
        if prompt_id not in self.usage_stats:
            self.usage_stats[prompt_id] = {
                "total_uses": 0,
                "successful_uses": 0,
                "quality_scores": [],
                "last_used": None
            }
        
        stats = self.usage_stats[prompt_id]
        stats["total_uses"] += 1
        stats["last_used"] = datetime.now()
        
        if success:
            stats["successful_uses"] += 1
        
        if response_quality is not None:
            stats["quality_scores"].append(response_quality)
            
            # Update effectiveness score (average of recent quality scores)
            recent_scores = stats["quality_scores"][-10:]  # Last 10 scores
            prompt.effectiveness_score = sum(recent_scores) / len(recent_scores)
    
    def get_prompt_analytics(self, prompt_id: str) -> Optional[Dict[str, Any]]:
        """Get analytics for a specific prompt."""
        prompt = self.get_prompt(prompt_id)
        if not prompt:
            return None
        
        stats = self.usage_stats.get(prompt_id, {})
        
        success_rate = 0.0
        if stats.get("total_uses", 0) > 0:
            success_rate = stats["successful_uses"] / stats["total_uses"]
        
        avg_quality = 0.0
        quality_scores = stats.get("quality_scores", [])
        if quality_scores:
            avg_quality = sum(quality_scores) / len(quality_scores)
        
        return {
            "prompt_id": prompt_id,
            "version": prompt.version,
            "usage_count": prompt.usage_count,
            "success_rate": success_rate,
            "effectiveness_score": prompt.effectiveness_score,
            "average_quality": avg_quality,
            "created_at": prompt.created_at.isoformat(),
            "last_updated": prompt.updated_at.isoformat(),
            "last_used": stats.get("last_used").isoformat() if stats.get("last_used") else None
        }
    
    def _get_base_prompt_id(self, prompt_id: str) -> str:
        """Extract base prompt ID from versioned ID."""
        # Remove version suffix if present
        if "_v" in prompt_id:
            return prompt_id.rsplit("_v", 1)[0]
        return prompt_id
    
    def export_prompts(self) -> Dict[str, Any]:
        """Export all prompts for backup or migration."""
        return {
            "prompts": {
                pid: {
                    "prompt_id": p.prompt_id,
                    "name": p.name,
                    "prompt_type": p.prompt_type.value,
                    "agent_type": p.agent_type,
                    "content": p.content,
                    "version": p.version,
                    "description": p.description,
                    "variables": p.variables,
                    "created_at": p.created_at.isoformat(),
                    "updated_at": p.updated_at.isoformat(),
                    "usage_count": p.usage_count,
                    "effectiveness_score": p.effectiveness_score,
                    "metadata": p.metadata
                }
                for pid, p in self.prompts.items()
            },
            "agent_mappings": self.agent_prompt_mappings,
            "usage_stats": {
                pid: {
                    **stats,
                    "last_used": stats["last_used"].isoformat() if stats.get("last_used") else None
                }
                for pid, stats in self.usage_stats.items()
            }
        }
    
    def get_registry_stats(self) -> Dict[str, Any]:
        """Get registry statistics."""
        type_counts = {}
        agent_counts = {}
        
        for prompt in self.prompts.values():
            # Count by type
            prompt_type = prompt.prompt_type.value
            type_counts[prompt_type] = type_counts.get(prompt_type, 0) + 1
            
            # Count by agent
            agent_type = prompt.agent_type
            agent_counts[agent_type] = agent_counts.get(agent_type, 0) + 1
        
        total_usage = sum(p.usage_count for p in self.prompts.values())
        avg_effectiveness = sum(p.effectiveness_score for p in self.prompts.values()) / len(self.prompts) if self.prompts else 0
        
        return {
            "total_prompts": len(self.prompts),
            "prompts_by_type": type_counts,
            "prompts_by_agent": agent_counts,
            "total_usage": total_usage,
            "average_effectiveness": avg_effectiveness,
            "agent_mappings": len(self.agent_prompt_mappings)
        }