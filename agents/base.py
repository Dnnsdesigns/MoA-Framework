"""
Base Agent class for the MoA framework.

Provides the foundational structure and interface for all agents
in the Mixture of Agents system.
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import logging
import asyncio


class AgentState(Enum):
    """States an agent can be in."""
    IDLE = "idle"
    BUSY = "busy"
    ERROR = "error"
    OFFLINE = "offline"


@dataclass
class AgentMetrics:
    """Performance metrics for an agent."""
    tasks_completed: int = 0
    tasks_failed: int = 0
    total_execution_time: float = 0.0
    average_execution_time: float = 0.0
    success_rate: float = 1.0
    last_activity: Optional[datetime] = None


@dataclass
class AgentCapability:
    """Represents a capability an agent possesses."""
    name: str
    description: str
    parameters: Dict[str, Any] = field(default_factory=dict)
    confidence: float = 1.0  # Agent's confidence in this capability


class Agent(ABC):
    """
    Abstract base class for all agents in the MoA framework.
    
    Provides common functionality including:
    - State management
    - Communication with other agents
    - Memory integration
    - Performance tracking
    - Tool access
    """
    
    def __init__(
        self,
        agent_id: str,
        agent_type: str,
        name: str,
        description: str,
        capabilities: Optional[List[AgentCapability]] = None
    ):
        self.agent_id = agent_id
        self.agent_type = agent_type
        self.name = name
        self.description = description
        self.capabilities = capabilities or []
        
        # State management
        self.state = AgentState.IDLE
        self.current_task = None
        self.metrics = AgentMetrics()
        
        # Communication and memory
        self.memory_graph = None  # Set by coordinator
        self.tool_interface = None  # Set by coordinator
        self.message_queue = asyncio.Queue()
        
        # Logging
        self.logger = logging.getLogger(f"agent.{agent_id}")
        
        # Agent-specific configuration
        self.config = {}
        
        # Initialize agent
        self._initialize()
    
    def _initialize(self):
        """Initialize agent-specific setup."""
        self.logger.info(f"Initialized {self.agent_type} agent: {self.name}")
    
    @abstractmethod
    async def execute_action(self, action: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a specific action with given parameters.
        
        Args:
            action: The name of the action to execute
            parameters: Parameters for the action
            
        Returns:
            Dict containing the result of the action
        """
        pass
    
    @abstractmethod
    def get_system_prompt(self) -> str:
        """
        Get the system prompt for this agent.
        
        Returns:
            The system prompt string that defines this agent's role and behavior
        """
        pass
    
    def add_capability(self, capability: AgentCapability):
        """Add a new capability to this agent."""
        self.capabilities.append(capability)
        self.logger.info(f"Added capability: {capability.name}")
    
    def get_capability(self, name: str) -> Optional[AgentCapability]:
        """Get a capability by name."""
        return next((cap for cap in self.capabilities if cap.name == name), None)
    
    def list_capabilities(self) -> List[str]:
        """List all capability names."""
        return [cap.name for cap in self.capabilities]
    
    async def send_message(self, recipient_id: str, message: Dict[str, Any]):
        """Send a message to another agent."""
        if self.message_queue:
            await self.message_queue.put({
                "from": self.agent_id,
                "to": recipient_id,
                "timestamp": datetime.now(),
                "content": message
            })
    
    async def receive_message(self) -> Optional[Dict[str, Any]]:
        """Receive a message from the queue."""
        try:
            return await asyncio.wait_for(self.message_queue.get(), timeout=0.1)
        except asyncio.TimeoutError:
            return None
    
    def update_state(self, new_state: AgentState):
        """Update the agent's state."""
        old_state = self.state
        self.state = new_state
        self.logger.debug(f"State changed: {old_state.value} -> {new_state.value}")
    
    def record_task_completion(self, success: bool, execution_time: float):
        """Record metrics for a completed task."""
        self.metrics.last_activity = datetime.now()
        
        if success:
            self.metrics.tasks_completed += 1
        else:
            self.metrics.tasks_failed += 1
        
        # Update execution time metrics
        total_tasks = self.metrics.tasks_completed + self.metrics.tasks_failed
        self.metrics.total_execution_time += execution_time
        self.metrics.average_execution_time = self.metrics.total_execution_time / total_tasks
        
        # Update success rate
        self.metrics.success_rate = self.metrics.tasks_completed / total_tasks
        
        self.logger.debug(f"Task completed. Success: {success}, Time: {execution_time:.2f}s")
    
    def get_status(self) -> Dict[str, Any]:
        """Get comprehensive status information."""
        return {
            "agent_id": self.agent_id,
            "agent_type": self.agent_type,
            "name": self.name,
            "state": self.state.value,
            "current_task": self.current_task,
            "capabilities": [cap.name for cap in self.capabilities],
            "metrics": {
                "tasks_completed": self.metrics.tasks_completed,
                "tasks_failed": self.metrics.tasks_failed,
                "success_rate": self.metrics.success_rate,
                "average_execution_time": self.metrics.average_execution_time,
                "last_activity": self.metrics.last_activity.isoformat() if self.metrics.last_activity else None
            }
        }
    
    async def think(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Agent's reasoning process before taking action.
        
        This method can be overridden by specific agents to implement
        their own reasoning patterns.
        """
        return {
            "agent_id": self.agent_id,
            "reasoning": "Base agent thinking process",
            "context_analysis": f"Received context with {len(context)} items",
            "recommended_action": None
        }
    
    async def reflect(self, recent_actions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Reflect on recent actions and performance.
        
        Used by the Reflector agent and can be overridden by other agents
        for self-improvement.
        """
        return {
            "agent_id": self.agent_id,
            "reflection": "Base agent reflection",
            "actions_analyzed": len(recent_actions),
            "insights": [],
            "improvement_suggestions": []
        }
    
    def set_memory_graph(self, memory_graph):
        """Set the memory graph reference."""
        self.memory_graph = memory_graph
        self.logger.debug("Memory graph reference set")
    
    def set_tool_interface(self, tool_interface):
        """Set the tool interface reference."""
        self.tool_interface = tool_interface
        self.logger.debug("Tool interface reference set")
    
    def configure(self, config: Dict[str, Any]):
        """Configure the agent with specific settings."""
        self.config.update(config)
        self.logger.info(f"Agent configured with {len(config)} settings")
    
    async def use_tool(self, tool_name: str, **kwargs) -> Dict[str, Any]:
        """Use a tool through the tool interface."""
        if not self.tool_interface:
            raise RuntimeError("Tool interface not available")
        
        result = await self.tool_interface.execute_tool(tool_name, **kwargs)
        
        # Record tool usage in memory if available
        if self.memory_graph:
            from ..core.memory_graph import MemoryType
            self.memory_graph.add_memory(
                memory_id=f"tool_usage_{self.agent_id}_{datetime.now().timestamp()}",
                memory_type=MemoryType.PROCEDURAL,
                content={
                    "agent_id": self.agent_id,
                    "tool_name": tool_name,
                    "parameters": kwargs,
                    "success": result.success,
                    "result": result.data if result.success else result.error_msg
                },
                importance=0.6,
                tags=["tool_usage", tool_name, self.agent_type]
            )
        
        return {
            "success": result.success,
            "data": result.data,
            "error": result.error_msg,
            "execution_time": result.execution_time
        }
    
    def __str__(self):
        """String representation of the agent."""
        return f"{self.agent_type}({self.agent_id}): {self.name}"
    
    def __repr__(self):
        """Detailed string representation of the agent."""
        return f"Agent(id='{self.agent_id}', type='{self.agent_type}', state='{self.state.value}')"