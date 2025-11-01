"""
Tool Interface Layer for the MoA framework.

Provides standardized access to external APIs and simulated environments.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass
from enum import Enum
import asyncio
import logging


class ToolType(Enum):
    """Types of tools available in the interface."""
    API = "api"
    SIMULATION = "simulation"
    FILE_SYSTEM = "file_system"
    VERSION_CONTROL = "version_control"
    CONTAINER = "container"
    DESIGN = "design"


@dataclass
class ToolResult:
    """Result from a tool execution."""
    success: bool
    data: Any
    error_msg: Optional[str] = None
    execution_time: float = 0.0
    metadata: Dict[str, Any] = None


class Tool(ABC):
    """Abstract base class for all tools."""
    
    def __init__(self, name: str, tool_type: ToolType, description: str):
        self.name = name
        self.tool_type = tool_type
        self.description = description
        self.logger = logging.getLogger(f"tool.{name}")
    
    @abstractmethod
    async def execute(self, **kwargs) -> ToolResult:
        """Execute the tool with given parameters."""
        pass
    
    @abstractmethod
    def get_schema(self) -> Dict[str, Any]:
        """Get the parameter schema for this tool."""
        pass


class GitHubTool(Tool):
    """Tool for GitHub operations."""
    
    def __init__(self, api_key: Optional[str] = None):
        super().__init__("github", ToolType.VERSION_CONTROL, "GitHub API operations")
        self.api_key = api_key
    
    async def execute(self, action: str, **kwargs) -> ToolResult:
        """Execute GitHub operations."""
        try:
            if action == "create_repo":
                return await self._create_repo(**kwargs)
            elif action == "list_repos":
                return await self._list_repos(**kwargs)
            elif action == "create_issue":
                return await self._create_issue(**kwargs)
            else:
                return ToolResult(
                    success=False,
                    data=None,
                    error_msg=f"Unknown GitHub action: {action}"
                )
        except Exception as e:
            return ToolResult(
                success=False,
                data=None,
                error_msg=str(e)
            )
    
    async def _create_repo(self, name: str, description: str = "", private: bool = False) -> ToolResult:
        """Create a new GitHub repository."""
        # Simulated implementation
        repo_data = {
            "name": name,
            "description": description,
            "private": private,
            "url": f"https://github.com/user/{name}",
            "created_at": "2023-10-31T00:00:00Z"
        }
        
        return ToolResult(
            success=True,
            data=repo_data,
            metadata={"action": "create_repo"}
        )
    
    async def _list_repos(self, user: str) -> ToolResult:
        """List repositories for a user."""
        # Simulated implementation
        repos = [
            {"name": "repo1", "url": f"https://github.com/{user}/repo1"},
            {"name": "repo2", "url": f"https://github.com/{user}/repo2"}
        ]
        
        return ToolResult(
            success=True,
            data=repos,
            metadata={"action": "list_repos", "user": user}
        )
    
    async def _create_issue(self, repo: str, title: str, body: str = "") -> ToolResult:
        """Create a new issue."""
        issue_data = {
            "title": title,
            "body": body,
            "number": 1,
            "url": f"https://github.com/{repo}/issues/1"
        }
        
        return ToolResult(
            success=True,
            data=issue_data,
            metadata={"action": "create_issue", "repo": repo}
        )
    
    def get_schema(self) -> Dict[str, Any]:
        """Get the parameter schema for GitHub operations."""
        return {
            "create_repo": {
                "name": {"type": "string", "required": True},
                "description": {"type": "string", "required": False},
                "private": {"type": "boolean", "required": False}
            },
            "list_repos": {
                "user": {"type": "string", "required": True}
            },
            "create_issue": {
                "repo": {"type": "string", "required": True},
                "title": {"type": "string", "required": True},
                "body": {"type": "string", "required": False}
            }
        }


class DockerTool(Tool):
    """Tool for Docker operations."""
    
    def __init__(self):
        super().__init__("docker", ToolType.CONTAINER, "Docker container operations")
    
    async def execute(self, action: str, **kwargs) -> ToolResult:
        """Execute Docker operations."""
        try:
            if action == "build":
                return await self._build_image(**kwargs)
            elif action == "run":
                return await self._run_container(**kwargs)
            elif action == "list":
                return await self._list_containers(**kwargs)
            else:
                return ToolResult(
                    success=False,
                    data=None,
                    error_msg=f"Unknown Docker action: {action}"
                )
        except Exception as e:
            return ToolResult(
                success=False,
                data=None,
                error_msg=str(e)
            )
    
    async def _build_image(self, dockerfile_path: str, tag: str) -> ToolResult:
        """Build a Docker image."""
        # Simulated implementation
        return ToolResult(
            success=True,
            data={"image_id": f"sha256:abc123", "tag": tag},
            metadata={"action": "build", "dockerfile_path": dockerfile_path}
        )
    
    async def _run_container(self, image: str, **options) -> ToolResult:
        """Run a Docker container."""
        # Simulated implementation
        return ToolResult(
            success=True,
            data={"container_id": "container_abc123", "status": "running"},
            metadata={"action": "run", "image": image}
        )
    
    async def _list_containers(self) -> ToolResult:
        """List Docker containers."""
        # Simulated implementation
        containers = [
            {"id": "container_1", "image": "nginx", "status": "running"},
            {"id": "container_2", "image": "postgres", "status": "stopped"}
        ]
        
        return ToolResult(
            success=True,
            data=containers,
            metadata={"action": "list"}
        )
    
    def get_schema(self) -> Dict[str, Any]:
        """Get the parameter schema for Docker operations."""
        return {
            "build": {
                "dockerfile_path": {"type": "string", "required": True},
                "tag": {"type": "string", "required": True}
            },
            "run": {
                "image": {"type": "string", "required": True},
                "ports": {"type": "dict", "required": False},
                "volumes": {"type": "dict", "required": False}
            },
            "list": {}
        }


class ToolInterface:
    """
    Unified interface for accessing all tools.
    
    Manages tool registration, execution, and result handling.
    """
    
    def __init__(self):
        self.tools: Dict[str, Tool] = {}
        self.logger = logging.getLogger("tool_interface")
        self._register_default_tools()
    
    def _register_default_tools(self):
        """Register default tools."""
        self.register_tool(GitHubTool())
        self.register_tool(DockerTool())
    
    def register_tool(self, tool: Tool):
        """Register a new tool."""
        self.tools[tool.name] = tool
        self.logger.info(f"Registered tool: {tool.name}")
    
    def unregister_tool(self, tool_name: str):
        """Unregister a tool."""
        if tool_name in self.tools:
            del self.tools[tool_name]
            self.logger.info(f"Unregistered tool: {tool_name}")
    
    def get_tool(self, tool_name: str) -> Optional[Tool]:
        """Get a tool by name."""
        return self.tools.get(tool_name)
    
    def list_tools(self) -> List[str]:
        """List all registered tools."""
        return list(self.tools.keys())
    
    async def execute_tool(self, tool_name: str, **kwargs) -> ToolResult:
        """Execute a tool with the given parameters."""
        if tool_name not in self.tools:
            return ToolResult(
                success=False,
                data=None,
                error_msg=f"Tool '{tool_name}' not found"
            )
        
        tool = self.tools[tool_name]
        self.logger.info(f"Executing tool: {tool_name}")
        
        result = await tool.execute(**kwargs)
        
        if result.success:
            self.logger.info(f"Tool {tool_name} executed successfully")
        else:
            self.logger.error(f"Tool {tool_name} failed: {result.error_msg}")
        
        return result
    
    def get_tool_schema(self, tool_name: str) -> Optional[Dict[str, Any]]:
        """Get the schema for a tool."""
        if tool_name in self.tools:
            return self.tools[tool_name].get_schema()
        return None
    
    def get_all_schemas(self) -> Dict[str, Dict[str, Any]]:
        """Get schemas for all registered tools."""
        return {
            name: tool.get_schema() 
            for name, tool in self.tools.items()
        }