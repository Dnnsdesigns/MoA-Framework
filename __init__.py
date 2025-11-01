"""
Mixture of Agents (MoA) Framework

A modular, reflective, temporally-aware multi-agent system.
"""

__version__ = "0.1.0"
__author__ = "MoA Framework Team"

from .core.coordinator import Coordinator
from .core.scheduler import Scheduler
from .agents.base import Agent

__all__ = ["Coordinator", "Scheduler", "Agent"]