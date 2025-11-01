"""
Prompt loader utility for the MoA framework.

Handles loading and managing system prompts for different agents.
"""

import os
from typing import Dict, Optional
from pathlib import Path


class PromptLoader:
    """
    Utility class for loading and managing agent prompts.
    
    Handles loading prompts from files, caching, and template substitution.
    """
    
    def __init__(self, prompts_dir: str = None):
        """Initialize the prompt loader with a prompts directory."""
        if prompts_dir is None:
            # Default to prompts directory relative to this file
            current_dir = Path(__file__).parent.parent
            prompts_dir = current_dir / "prompts"
        
        self.prompts_dir = Path(prompts_dir)
        self._prompt_cache: Dict[str, str] = {}
        
        # Ensure prompts directory exists
        self.prompts_dir.mkdir(exist_ok=True)
    
    def load_prompt(self, agent_type: str, use_cache: bool = True) -> Optional[str]:
        """
        Load a prompt for a specific agent type.
        
        Args:
            agent_type: The type of agent (e.g., 'architect', 'critic')
            use_cache: Whether to use cached prompts
            
        Returns:
            The prompt string or None if not found
        """
        # Check cache first
        if use_cache and agent_type in self._prompt_cache:
            return self._prompt_cache[agent_type]
        
        # Try to load from file
        prompt_file = self.prompts_dir / f"{agent_type}_prompt.txt"
        
        if not prompt_file.exists():
            return None
        
        try:
            with open(prompt_file, 'r', encoding='utf-8') as f:
                prompt = f.read().strip()
            
            # Cache the prompt
            self._prompt_cache[agent_type] = prompt
            return prompt
            
        except Exception as e:
            print(f"Error loading prompt for {agent_type}: {e}")
            return None
    
    def save_prompt(self, agent_type: str, prompt: str) -> bool:
        """
        Save a prompt for a specific agent type.
        
        Args:
            agent_type: The type of agent
            prompt: The prompt content
            
        Returns:
            True if successful, False otherwise
        """
        try:
            prompt_file = self.prompts_dir / f"{agent_type}_prompt.txt"
            
            with open(prompt_file, 'w', encoding='utf-8') as f:
                f.write(prompt)
            
            # Update cache
            self._prompt_cache[agent_type] = prompt
            return True
            
        except Exception as e:
            print(f"Error saving prompt for {agent_type}: {e}")
            return False
    
    def list_available_prompts(self) -> list:
        """List all available prompt files."""
        if not self.prompts_dir.exists():
            return []
        
        prompt_files = []
        for file_path in self.prompts_dir.glob("*_prompt.txt"):
            agent_type = file_path.stem.replace("_prompt", "")
            prompt_files.append(agent_type)
        
        return sorted(prompt_files)
    
    def reload_prompts(self):
        """Clear cache and reload all prompts."""
        self._prompt_cache.clear()
    
    def substitute_template_vars(self, prompt: str, variables: Dict[str, str]) -> str:
        """
        Substitute template variables in a prompt.
        
        Args:
            prompt: The prompt with template variables like {variable_name}
            variables: Dictionary of variable names to values
            
        Returns:
            Prompt with variables substituted
        """
        try:
            return prompt.format(**variables)
        except KeyError as e:
            print(f"Warning: Template variable {e} not found in variables dict")
            return prompt
        except Exception as e:
            print(f"Error substituting template variables: {e}")
            return prompt
    
    def get_prompt_with_context(
        self, 
        agent_type: str, 
        context_vars: Dict[str, str] = None
    ) -> Optional[str]:
        """
        Get a prompt with context variables substituted.
        
        Args:
            agent_type: The type of agent
            context_vars: Variables to substitute in the template
            
        Returns:
            The processed prompt or None if not found
        """
        base_prompt = self.load_prompt(agent_type)
        if base_prompt is None:
            return None
        
        if context_vars:
            return self.substitute_template_vars(base_prompt, context_vars)
        
        return base_prompt