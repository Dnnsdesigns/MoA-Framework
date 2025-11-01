"""
Configuration management for the MoA framework.

Handles loading and managing configuration settings from various sources.
"""

import os
import json
import yaml
from typing import Dict, Any, Optional, Union
from pathlib import Path
from dataclasses import dataclass, asdict


@dataclass
class CoordinatorConfig:
    """Configuration for the Coordinator."""
    max_concurrent_workflows: int = 5
    workflow_timeout_minutes: int = 60
    enable_reflection: bool = True
    reflection_interval_minutes: int = 30


@dataclass
class SchedulerConfig:
    """Configuration for the Scheduler."""
    max_concurrent_tasks: int = 10
    task_timeout_minutes: int = 30
    enable_retry: bool = True
    max_retries: int = 3
    retry_delay_seconds: int = 5


@dataclass
class MemoryConfig:
    """Configuration for the Memory Graph."""
    max_nodes: int = 10000
    decay_factor: float = 0.99
    cleanup_interval_minutes: int = 60
    importance_threshold: float = 0.1


@dataclass
class AgentConfig:
    """Configuration for individual agents."""
    default_capacity: int = 2
    timeout_seconds: int = 300
    enable_learning: bool = True
    confidence_threshold: float = 0.7


@dataclass
class LoggingConfig:
    """Configuration for logging."""
    level: str = "INFO"
    log_to_file: bool = True
    log_to_console: bool = True
    log_dir: str = "logs"
    max_file_size_mb: int = 10
    backup_count: int = 5


@dataclass
class SystemConfig:
    """Main system configuration."""
    coordinator: CoordinatorConfig = CoordinatorConfig()
    scheduler: SchedulerConfig = SchedulerConfig()
    memory: MemoryConfig = MemoryConfig()
    agents: AgentConfig = AgentConfig()
    logging: LoggingConfig = LoggingConfig()
    
    # Environment settings
    environment: str = "development"
    debug: bool = False
    
    # Tool configurations
    enable_github_tool: bool = True
    enable_docker_tool: bool = True
    
    # Security settings
    api_key_length: int = 32
    session_timeout_minutes: int = 60


class Config:
    """
    Configuration manager for the MoA framework.
    
    Supports loading configuration from:
    - Environment variables
    - JSON files
    - YAML files
    - Direct dictionary input
    """
    
    def __init__(self, config_file: Optional[str] = None):
        """
        Initialize configuration manager.
        
        Args:
            config_file: Path to configuration file (JSON or YAML)
        """
        self._config = SystemConfig()
        self._config_file = config_file
        
        # Load configuration from various sources
        self._load_config()
    
    def _load_config(self):
        """Load configuration from various sources in priority order."""
        # 1. Load from file if specified
        if self._config_file:
            self._load_from_file(self._config_file)
        else:
            # Try to find default config files
            default_files = [
                "config.yaml",
                "config.yml", 
                "config.json",
                "moa_config.yaml",
                "moa_config.json"
            ]
            
            for file_path in default_files:
                if Path(file_path).exists():
                    self._load_from_file(file_path)
                    break
        
        # 2. Override with environment variables
        self._load_from_env()
    
    def _load_from_file(self, file_path: str):
        """Load configuration from JSON or YAML file."""
        file_path = Path(file_path)
        
        if not file_path.exists():
            return
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                if file_path.suffix.lower() in ['.yaml', '.yml']:
                    data = yaml.safe_load(f)
                else:
                    data = json.load(f)
            
            if data:
                self._update_config_from_dict(data)
                
        except Exception as e:
            print(f"Warning: Could not load config from {file_path}: {e}")
    
    def _load_from_env(self):
        """Load configuration from environment variables."""
        env_mappings = {
            # Coordinator settings
            'MOA_MAX_CONCURRENT_WORKFLOWS': ('coordinator.max_concurrent_workflows', int),
            'MOA_WORKFLOW_TIMEOUT': ('coordinator.workflow_timeout_minutes', int),
            'MOA_ENABLE_REFLECTION': ('coordinator.enable_reflection', bool),
            
            # Scheduler settings
            'MOA_MAX_CONCURRENT_TASKS': ('scheduler.max_concurrent_tasks', int),
            'MOA_TASK_TIMEOUT': ('scheduler.task_timeout_minutes', int),
            'MOA_MAX_RETRIES': ('scheduler.max_retries', int),
            
            # Memory settings
            'MOA_MAX_MEMORY_NODES': ('memory.max_nodes', int),
            'MOA_MEMORY_DECAY_FACTOR': ('memory.decay_factor', float),
            
            # System settings
            'MOA_ENVIRONMENT': ('environment', str),
            'MOA_DEBUG': ('debug', bool),
            'MOA_LOG_LEVEL': ('logging.level', str),
            'MOA_LOG_DIR': ('logging.log_dir', str),
        }
        
        for env_var, (config_path, value_type) in env_mappings.items():
            value = os.getenv(env_var)
            if value is not None:
                try:
                    # Convert value to appropriate type
                    if value_type == bool:
                        value = value.lower() in ('true', '1', 'yes', 'on')
                    elif value_type in (int, float):
                        value = value_type(value)
                    
                    # Set the configuration value
                    self._set_nested_value(config_path, value)
                
                except (ValueError, TypeError) as e:
                    print(f"Warning: Invalid value for {env_var}: {value} ({e})")
    
    def _update_config_from_dict(self, data: Dict[str, Any]):
        """Update configuration from dictionary data."""
        def update_dataclass(dc_instance, data_dict):
            for key, value in data_dict.items():
                if hasattr(dc_instance, key):
                    current_value = getattr(dc_instance, key)
                    
                    # If current value is a dataclass, recursively update
                    if hasattr(current_value, '__dataclass_fields__'):
                        if isinstance(value, dict):
                            update_dataclass(current_value, value)
                    else:
                        # Set the value directly
                        setattr(dc_instance, key, value)
        
        update_dataclass(self._config, data)
    
    def _set_nested_value(self, path: str, value: Any):
        """Set a nested configuration value using dot notation."""
        parts = path.split('.')
        current = self._config
        
        # Navigate to the parent object
        for part in parts[:-1]:
            if hasattr(current, part):
                current = getattr(current, part)
            else:
                return  # Path doesn't exist
        
        # Set the final value
        final_key = parts[-1]
        if hasattr(current, final_key):
            setattr(current, final_key, value)
    
    def get(self, path: str, default: Any = None) -> Any:
        """
        Get a configuration value using dot notation.
        
        Args:
            path: Dot-separated path to the configuration value
            default: Default value if path doesn't exist
            
        Returns:
            Configuration value or default
        """
        parts = path.split('.')
        current = self._config
        
        try:
            for part in parts:
                current = getattr(current, part)
            return current
        except AttributeError:
            return default
    
    def set(self, path: str, value: Any):
        """
        Set a configuration value using dot notation.
        
        Args:
            path: Dot-separated path to the configuration value
            value: Value to set
        """
        self._set_nested_value(path, value)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary."""
        return asdict(self._config)
    
    def save_to_file(self, file_path: str, format: str = 'yaml'):
        """
        Save configuration to file.
        
        Args:
            file_path: Path to save file
            format: File format ('yaml' or 'json')
        """
        config_dict = self.to_dict()
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                if format.lower() == 'yaml':
                    yaml.dump(config_dict, f, default_flow_style=False, indent=2)
                else:
                    json.dump(config_dict, f, indent=2)
        
        except Exception as e:
            print(f"Error saving config to {file_path}: {e}")
    
    @property
    def coordinator(self) -> CoordinatorConfig:
        """Get coordinator configuration."""
        return self._config.coordinator
    
    @property
    def scheduler(self) -> SchedulerConfig:
        """Get scheduler configuration."""
        return self._config.scheduler
    
    @property
    def memory(self) -> MemoryConfig:
        """Get memory configuration."""
        return self._config.memory
    
    @property
    def agents(self) -> AgentConfig:
        """Get agents configuration."""
        return self._config.agents
    
    @property
    def logging(self) -> LoggingConfig:
        """Get logging configuration."""
        return self._config.logging
    
    @property
    def environment(self) -> str:
        """Get environment setting."""
        return self._config.environment
    
    @property
    def debug(self) -> bool:
        """Get debug setting."""
        return self._config.debug


# Global configuration instance
_global_config: Optional[Config] = None


def get_config(config_file: Optional[str] = None) -> Config:
    """
    Get the global configuration instance.
    
    Args:
        config_file: Optional config file to load (only used on first call)
        
    Returns:
        Configuration instance
    """
    global _global_config
    
    if _global_config is None:
        _global_config = Config(config_file)
    
    return _global_config


def reload_config(config_file: Optional[str] = None):
    """
    Reload the global configuration.
    
    Args:
        config_file: Optional config file to load
    """
    global _global_config
    _global_config = Config(config_file)