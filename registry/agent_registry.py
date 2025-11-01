"""
Agent Registry for the MoA framework.

Manages agent instances, their capabilities, and lifecycle.
"""

from typing import Dict, List, Optional, Type, Any
from datetime import datetime
import logging

from ..agents.base import Agent, AgentState
from ..agents.architect import ArchitectAgent
from ..agents.frontend import FrontendAgent
from ..agents.backend import BackendAgent
from ..agents.devops import DevOpsAgent
from ..agents.qa import QAAgent
from ..agents.critic import CriticAgent
from ..agents.reflector import ReflectorAgent


class AgentRegistry:
    """
    Registry for managing agent instances and their lifecycle.
    
    Provides centralized management of agent creation, registration,
    and interaction within the MoA framework.
    """
    
    def __init__(self):
        self.agents: Dict[str, Agent] = {}
        self.agent_types: Dict[str, Type[Agent]] = {
            "architect": ArchitectAgent,
            "frontend": FrontendAgent,
            "backend": BackendAgent,
            "devops": DevOpsAgent,
            "qa": QAAgent,
            "critic": CriticAgent,
            "reflector": ReflectorAgent
        }
        self.logger = logging.getLogger("agent_registry")
        
        # Agent creation statistics
        self.creation_stats = {
            agent_type: 0 for agent_type in self.agent_types.keys()
        }
    
    def register_agent_type(self, agent_type: str, agent_class: Type[Agent]):
        """Register a new agent type."""
        self.agent_types[agent_type] = agent_class
        self.creation_stats[agent_type] = 0
        self.logger.info(f"Registered agent type: {agent_type}")
    
    def create_agent(
        self, 
        agent_type: str, 
        agent_id: Optional[str] = None,
        name: Optional[str] = None,
        config: Optional[Dict[str, Any]] = None
    ) -> Agent:
        """
        Create a new agent instance.
        
        Args:
            agent_type: Type of agent to create
            agent_id: Unique identifier (auto-generated if None)
            name: Display name for the agent
            config: Configuration dictionary for the agent
            
        Returns:
            Created agent instance
            
        Raises:
            ValueError: If agent_type is not registered
        """
        if agent_type not in self.agent_types:
            raise ValueError(f"Unknown agent type: {agent_type}")
        
        # Generate agent_id if not provided
        if agent_id is None:
            count = self.creation_stats[agent_type]
            agent_id = f"{agent_type}_{count:03d}"
        
        # Check for duplicate agent_id
        if agent_id in self.agents:
            raise ValueError(f"Agent with ID {agent_id} already exists")
        
        # Create agent instance
        agent_class = self.agent_types[agent_type]
        
        if name:
            agent = agent_class(agent_id, name)
        else:
            agent = agent_class(agent_id)
        
        # Configure agent if config provided
        if config:
            agent.configure(config)
        
        # Register the agent
        self.agents[agent_id] = agent
        self.creation_stats[agent_type] += 1
        
        self.logger.info(f"Created agent: {agent_id} ({agent_type})")
        return agent
    
    def register_agent(self, agent: Agent):
        """Register an existing agent instance."""
        if agent.agent_id in self.agents:
            raise ValueError(f"Agent with ID {agent.agent_id} already exists")
        
        self.agents[agent.agent_id] = agent
        self.logger.info(f"Registered existing agent: {agent.agent_id}")
    
    def get_agent(self, agent_id: str) -> Optional[Agent]:
        """Get an agent by ID."""
        return self.agents.get(agent_id)
    
    def get_agents_by_type(self, agent_type: str) -> List[Agent]:
        """Get all agents of a specific type."""
        return [
            agent for agent in self.agents.values()
            if agent.agent_type == agent_type
        ]
    
    def get_available_agents(self, agent_type: str) -> List[Agent]:
        """Get all available (idle) agents of a specific type."""
        return [
            agent for agent in self.get_agents_by_type(agent_type)
            if agent.state == AgentState.IDLE
        ]
    
    def remove_agent(self, agent_id: str) -> bool:
        """Remove an agent from the registry."""
        if agent_id in self.agents:
            agent = self.agents[agent_id]
            del self.agents[agent_id]
            self.logger.info(f"Removed agent: {agent_id}")
            return True
        return False
    
    def list_agents(self) -> List[str]:
        """List all registered agent IDs."""
        return list(self.agents.keys())
    
    def list_agent_types(self) -> List[str]:
        """List all available agent types."""
        return list(self.agent_types.keys())
    
    def get_agent_status(self, agent_id: str) -> Optional[Dict[str, Any]]:
        """Get status information for an agent."""
        agent = self.get_agent(agent_id)
        if agent:
            return agent.get_status()
        return None
    
    def get_all_agent_statuses(self) -> Dict[str, Dict[str, Any]]:
        """Get status information for all agents."""
        return {
            agent_id: agent.get_status()
            for agent_id, agent in self.agents.items()
        }
    
    def get_registry_stats(self) -> Dict[str, Any]:
        """Get registry statistics."""
        type_counts = {}
        state_counts = {}
        
        for agent in self.agents.values():
            # Count by type
            agent_type = agent.agent_type
            type_counts[agent_type] = type_counts.get(agent_type, 0) + 1
            
            # Count by state
            state = agent.state.value
            state_counts[state] = state_counts.get(state, 0) + 1
        
        return {
            "total_agents": len(self.agents),
            "agents_by_type": type_counts,
            "agents_by_state": state_counts,
            "creation_stats": self.creation_stats.copy(),
            "available_types": list(self.agent_types.keys())
        }
    
    def shutdown_all_agents(self):
        """Shutdown all agents and clear the registry."""
        for agent_id, agent in self.agents.items():
            agent.update_state(AgentState.OFFLINE)
            self.logger.info(f"Shutdown agent: {agent_id}")
        
        self.agents.clear()
        self.logger.info("All agents shutdown and registry cleared")
    
    def create_default_agents(self) -> Dict[str, Agent]:
        """Create a default set of agents for the MoA system."""
        default_agents = {}
        
        # Create one agent of each type
        for agent_type in self.agent_types.keys():
            try:
                agent = self.create_agent(agent_type)
                default_agents[agent.agent_id] = agent
            except Exception as e:
                self.logger.error(f"Failed to create default {agent_type} agent: {e}")
        
        self.logger.info(f"Created {len(default_agents)} default agents")
        return default_agents