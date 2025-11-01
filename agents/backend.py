"""
Backend Agent implementation for the MoA framework.

The Backend Agent handles server-side logic, database operations,
and API development.
"""

from typing import Dict, Any
from datetime import datetime

from .base import Agent, AgentCapability, AgentState


class BackendAgent(Agent):
    """Backend Agent specialized in server-side development."""
    
    def __init__(self, agent_id: str, name: str = "Backend Developer"):
        capabilities = [
            AgentCapability(
                name="design_api",
                description="Design RESTful APIs",
                parameters={"specification": "dict", "endpoints": "list"},
                confidence=0.9
            ),
            AgentCapability(
                name="implement_database_schema",
                description="Design and implement database schemas",
                parameters={"requirements": "dict", "database_type": "str"},
                confidence=0.85
            )
        ]
        
        super().__init__(
            agent_id=agent_id,
            agent_type="backend",
            name=name,
            description="Specializes in server-side development and data management",
            capabilities=capabilities
        )
    
    def get_system_prompt(self) -> str:
        return """You are the Backend Agent specializing in server-side development, API design, and data management."""
    
    async def execute_action(self, action: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        self.update_state(AgentState.BUSY)
        result = {
            "success": True,
            "data": {"action": action, "result": f"Backend action {action} completed"},
            "error": None
        }
        self.update_state(AgentState.IDLE)
        return result