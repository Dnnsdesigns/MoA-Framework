"""
Logging configuration for the MoA framework.

Provides centralized logging setup and utilities.
"""

import logging
import logging.handlers
import os
from datetime import datetime
from pathlib import Path
from typing import Optional


def setup_logging(
    log_level: str = "INFO",
    log_dir: str = None,
    log_to_file: bool = True,
    log_to_console: bool = True,
    max_file_size: int = 10485760,  # 10MB
    backup_count: int = 5
) -> logging.Logger:
    """
    Set up logging configuration for the MoA framework.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_dir: Directory for log files (defaults to ./logs)
        log_to_file: Whether to log to files
        log_to_console: Whether to log to console
        max_file_size: Maximum size of log files before rotation
        backup_count: Number of backup log files to keep
        
    Returns:
        Configured logger instance
    """
    # Create log directory if logging to file
    if log_to_file:
        if log_dir is None:
            log_dir = Path("logs")
        else:
            log_dir = Path(log_dir)
        
        log_dir.mkdir(exist_ok=True)
    
    # Set up root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, log_level.upper()))
    
    # Clear any existing handlers
    root_logger.handlers = []
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Add console handler
    if log_to_console:
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        root_logger.addHandler(console_handler)
    
    # Add file handler with rotation
    if log_to_file:
        log_file = log_dir / f"moa_{datetime.now().strftime('%Y%m%d')}.log"
        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=max_file_size,
            backupCount=backup_count
        )
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)
    
    return root_logger


def get_logger(name: str, level: Optional[str] = None) -> logging.Logger:
    """
    Get a logger instance for a specific component.
    
    Args:
        name: Logger name (typically module or class name)
        level: Optional logging level override
        
    Returns:
        Logger instance
    """
    logger = logging.getLogger(name)
    
    if level:
        logger.setLevel(getattr(logging, level.upper()))
    
    return logger


class StructuredLogger:
    """
    Structured logging utility for the MoA framework.
    
    Provides methods for logging structured data that can be easily
    parsed and analyzed.
    """
    
    def __init__(self, name: str):
        self.logger = get_logger(name)
    
    def log_agent_action(
        self,
        agent_id: str,
        agent_type: str,
        action: str,
        status: str,
        duration: float = None,
        details: dict = None
    ):
        """Log an agent action with structured data."""
        log_data = {
            "event_type": "agent_action",
            "agent_id": agent_id,
            "agent_type": agent_type,
            "action": action,
            "status": status,
            "timestamp": datetime.now().isoformat()
        }
        
        if duration is not None:
            log_data["duration_seconds"] = duration
        
        if details:
            log_data["details"] = details
        
        self.logger.info(f"STRUCTURED_LOG: {log_data}")
    
    def log_workflow_event(
        self,
        workflow_id: str,
        event_type: str,
        status: str,
        details: dict = None
    ):
        """Log a workflow event with structured data."""
        log_data = {
            "event_type": "workflow_event",
            "workflow_id": workflow_id,
            "workflow_event": event_type,
            "status": status,
            "timestamp": datetime.now().isoformat()
        }
        
        if details:
            log_data["details"] = details
        
        self.logger.info(f"STRUCTURED_LOG: {log_data}")
    
    def log_performance_metric(
        self,
        metric_name: str,
        metric_value: float,
        metric_unit: str,
        component: str = None,
        tags: dict = None
    ):
        """Log a performance metric."""
        log_data = {
            "event_type": "performance_metric",
            "metric_name": metric_name,
            "metric_value": metric_value,
            "metric_unit": metric_unit,
            "timestamp": datetime.now().isoformat()
        }
        
        if component:
            log_data["component"] = component
        
        if tags:
            log_data["tags"] = tags
        
        self.logger.info(f"STRUCTURED_LOG: {log_data}")
    
    def log_error_event(
        self,
        error_type: str,
        error_message: str,
        component: str = None,
        stack_trace: str = None,
        context: dict = None
    ):
        """Log an error event with structured data."""
        log_data = {
            "event_type": "error",
            "error_type": error_type,
            "error_message": error_message,
            "timestamp": datetime.now().isoformat()
        }
        
        if component:
            log_data["component"] = component
        
        if stack_trace:
            log_data["stack_trace"] = stack_trace
        
        if context:
            log_data["context"] = context
        
        self.logger.error(f"STRUCTURED_LOG: {log_data}")


# Initialize default logging setup
_default_logger_initialized = False

def ensure_default_logging():
    """Ensure default logging is set up."""
    global _default_logger_initialized
    
    if not _default_logger_initialized:
        setup_logging()
        _default_logger_initialized = True


# Auto-initialize logging when module is imported
ensure_default_logging()