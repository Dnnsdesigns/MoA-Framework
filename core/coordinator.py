"""
Coordinator implementation for the MoA framework.

Acts as the cognitive cortex of the system, orchestrating agents,
managing workflows, and making high-level decisions.
"""

from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum
import asyncio
import logging

from .scheduler import Scheduler, Task, TaskPriority, TaskStatus
from .memory_graph import TemporalMemoryGraph, MemoryType
from .tool_interface import ToolInterface


class WorkflowStatus(Enum):
    """Status of a workflow execution."""
    CREATED = "created"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class WorkflowStep:
    """A step in a workflow definition."""
    id: str
    agent_type: str
    action: str
    parameters: Dict[str, Any]
    dependencies: List[str] = None
    condition: Optional[str] = None  # Conditional execution
    retry_count: int = 3


@dataclass
class Workflow:
    """A workflow definition consisting of multiple steps."""
    id: str
    name: str
    description: str
    steps: List[WorkflowStep]
    created_at: datetime
    status: WorkflowStatus = WorkflowStatus.CREATED
    result: Optional[Dict[str, Any]] = None


class Coordinator:
    """
    Central coordinator for the MoA framework.
    
    Manages workflows, orchestrates agent interactions, and maintains
    system-wide state through the temporal memory graph.
    """
    
    def __init__(
        self,
        scheduler: Optional[Scheduler] = None,
        memory_graph: Optional[TemporalMemoryGraph] = None,
        tool_interface: Optional[ToolInterface] = None
    ):
        self.scheduler = scheduler or Scheduler()
        self.memory_graph = memory_graph or TemporalMemoryGraph()
        self.tool_interface = tool_interface or ToolInterface()
        
        self.workflows: Dict[str, Workflow] = {}
        self.active_workflows: Dict[str, asyncio.Task] = {}
        self.logger = logging.getLogger("coordinator")
        
        # Agent registry
        self.agent_types = {
            "architect", "frontend", "backend", "devops", 
            "qa", "critic", "reflector"
        }
        
        # Initialize system
        self._initialize_system()
    
    def _initialize_system(self):
        """Initialize the coordinator system."""
        self.logger.info("Initializing MoA Coordinator")
        
        # Register default agents with scheduler
        for agent_type in self.agent_types:
            self.scheduler.register_agent(f"{agent_type}_001", agent_type, capacity=2)
        
        # Add initial system memory
        self.memory_graph.add_memory(
            memory_id="system_init",
            memory_type=MemoryType.EPISODIC,
            content={
                "event": "system_initialization",
                "timestamp": datetime.now().isoformat(),
                "agents_registered": list(self.agent_types)
            },
            importance=0.9,
            tags=["system", "initialization"]
        )
    
    def create_workflow(
        self,
        workflow_id: str,
        name: str,
        description: str,
        steps: List[Dict[str, Any]]
    ) -> Workflow:
        """Create a new workflow definition."""
        workflow_steps = []
        
        for step_data in steps:
            step = WorkflowStep(
                id=step_data["id"],
                agent_type=step_data["agent_type"],
                action=step_data["action"],
                parameters=step_data.get("parameters", {}),
                dependencies=step_data.get("dependencies", []),
                condition=step_data.get("condition"),
                retry_count=step_data.get("retry_count", 3)
            )
            workflow_steps.append(step)
        
        workflow = Workflow(
            id=workflow_id,
            name=name,
            description=description,
            steps=workflow_steps,
            created_at=datetime.now()
        )
        
        self.workflows[workflow_id] = workflow
        
        # Record workflow creation in memory
        self.memory_graph.add_memory(
            memory_id=f"workflow_created_{workflow_id}",
            memory_type=MemoryType.EPISODIC,
            content={
                "event": "workflow_created",
                "workflow_id": workflow_id,
                "name": name,
                "steps_count": len(workflow_steps),
                "agent_types": list(set(step.agent_type for step in workflow_steps))
            },
            importance=0.7,
            tags=["workflow", "creation", workflow_id]
        )
        
        self.logger.info(f"Created workflow '{name}' with {len(workflow_steps)} steps")
        return workflow
    
    async def execute_workflow(self, workflow_id: str) -> Dict[str, Any]:
        """Execute a workflow asynchronously."""
        if workflow_id not in self.workflows:
            raise ValueError(f"Workflow {workflow_id} not found")
        
        workflow = self.workflows[workflow_id]
        if workflow.status != WorkflowStatus.CREATED:
            raise ValueError(f"Workflow {workflow_id} cannot be executed in status {workflow.status}")
        
        workflow.status = WorkflowStatus.RUNNING
        
        # Start workflow execution
        execution_task = asyncio.create_task(self._run_workflow(workflow))
        self.active_workflows[workflow_id] = execution_task
        
        try:
            result = await execution_task
            workflow.status = WorkflowStatus.COMPLETED
            workflow.result = result
            
            # Record successful completion
            self.memory_graph.add_memory(
                memory_id=f"workflow_completed_{workflow_id}",
                memory_type=MemoryType.EPISODIC,
                content={
                    "event": "workflow_completed",
                    "workflow_id": workflow_id,
                    "result": result,
                    "duration": (datetime.now() - workflow.created_at).total_seconds()
                },
                importance=0.8,
                tags=["workflow", "completion", workflow_id]
            )
            
            return result
            
        except Exception as e:
            workflow.status = WorkflowStatus.FAILED
            workflow.result = {"error": str(e)}
            
            # Record failure
            self.memory_graph.add_memory(
                memory_id=f"workflow_failed_{workflow_id}",
                memory_type=MemoryType.EPISODIC,
                content={
                    "event": "workflow_failed",
                    "workflow_id": workflow_id,
                    "error": str(e)
                },
                importance=0.9,
                tags=["workflow", "failure", workflow_id]
            )
            
            self.logger.error(f"Workflow {workflow_id} failed: {e}")
            raise
        
        finally:
            if workflow_id in self.active_workflows:
                del self.active_workflows[workflow_id]
    
    async def _run_workflow(self, workflow: Workflow) -> Dict[str, Any]:
        """Execute the steps of a workflow."""
        self.logger.info(f"Executing workflow: {workflow.name}")
        
        # Submit all workflow steps as tasks
        task_mapping = {}  # workflow_step_id -> task_id
        
        for step in workflow.steps:
            task_id = f"{workflow.id}_{step.id}"
            
            # Convert step dependencies to task dependencies
            task_dependencies = set()
            if step.dependencies:
                for dep_step_id in step.dependencies:
                    dep_task_id = f"{workflow.id}_{dep_step_id}"
                    task_dependencies.add(dep_task_id)
            
            # Submit task to scheduler
            try:
                task = self.scheduler.submit_task(
                    task_id=task_id,
                    agent_type=step.agent_type,
                    action=step.action,
                    parameters=step.parameters,
                    priority=TaskPriority.NORMAL,
                    dependencies=task_dependencies
                )
                task_mapping[step.id] = task_id
                
            except Exception as e:
                self.logger.error(f"Failed to submit task for step {step.id}: {e}")
                raise
        
        # Wait for all tasks to complete
        results = {}
        failed_tasks = []
        
        while task_mapping:
            await asyncio.sleep(0.5)  # Check every 500ms
            
            completed_steps = []
            for step_id, task_id in task_mapping.items():
                task_status = self.scheduler.get_task_status(task_id)
                
                if task_status == TaskStatus.COMPLETED:
                    task = self.scheduler.tasks[task_id]
                    results[step_id] = task.result
                    completed_steps.append(step_id)
                    
                elif task_status == TaskStatus.FAILED:
                    task = self.scheduler.tasks[task_id]
                    failed_tasks.append({
                        "step_id": step_id,
                        "task_id": task_id,
                        "error": task.error
                    })
                    completed_steps.append(step_id)
            
            # Remove completed tasks
            for step_id in completed_steps:
                del task_mapping[step_id]
        
        if failed_tasks:
            raise Exception(f"Workflow failed with {len(failed_tasks)} failed tasks: {failed_tasks}")
        
        self.logger.info(f"Workflow {workflow.name} completed successfully")
        return {
            "workflow_id": workflow.id,
            "status": "completed",
            "step_results": results,
            "completion_time": datetime.now().isoformat()
        }
    
    def pause_workflow(self, workflow_id: str):
        """Pause an active workflow."""
        if workflow_id in self.active_workflows:
            workflow = self.workflows[workflow_id]
            workflow.status = WorkflowStatus.PAUSED
            # Note: Actual task pausing would require scheduler support
            self.logger.info(f"Paused workflow {workflow_id}")
    
    def cancel_workflow(self, workflow_id: str):
        """Cancel an active workflow."""
        if workflow_id in self.active_workflows:
            execution_task = self.active_workflows[workflow_id]
            execution_task.cancel()
            
            workflow = self.workflows[workflow_id] 
            workflow.status = WorkflowStatus.CANCELLED
            
            self.logger.info(f"Cancelled workflow {workflow_id}")
    
    def get_workflow_status(self, workflow_id: str) -> Optional[WorkflowStatus]:
        """Get the status of a workflow."""
        if workflow_id in self.workflows:
            return self.workflows[workflow_id].status
        return None
    
    async def reflect_and_optimize(self):
        """Perform system reflection and optimization."""
        self.logger.info("Starting system reflection and optimization")
        
        # Analyze recent performance
        agent_stats = self.scheduler.get_agent_statistics()
        
        # Get recent memories for analysis
        recent_memories = self.memory_graph.retrieve_memories(
            time_window=timedelta(hours=24),
            limit=50
        )
        
        # Analyze patterns and create reflective memory
        analysis = {
            "timestamp": datetime.now().isoformat(),
            "agent_performance": agent_stats,
            "memory_insights": {
                "total_memories": len(recent_memories),
                "memory_types": {}
            },
            "workflow_patterns": self._analyze_workflow_patterns()
        }
        
        # Count memory types
        for memory in recent_memories:
            mem_type = memory.memory_type.value
            analysis["memory_insights"]["memory_types"][mem_type] = \
                analysis["memory_insights"]["memory_types"].get(mem_type, 0) + 1
        
        # Store reflection as procedural memory
        self.memory_graph.add_memory(
            memory_id=f"system_reflection_{datetime.now().timestamp()}",
            memory_type=MemoryType.REFLECTIVE,
            content=analysis,
            importance=0.95,
            tags=["reflection", "optimization", "system_analysis"]
        )
        
        self.logger.info("System reflection completed")
        return analysis
    
    def _analyze_workflow_patterns(self) -> Dict[str, Any]:
        """Analyze patterns in workflow execution."""
        patterns = {
            "total_workflows": len(self.workflows),
            "status_distribution": {},
            "common_agent_sequences": [],
            "failure_patterns": []
        }
        
        # Analyze workflow statuses
        for workflow in self.workflows.values():
            status = workflow.status.value
            patterns["status_distribution"][status] = \
                patterns["status_distribution"].get(status, 0) + 1
        
        return patterns
    
    def get_system_state(self) -> Dict[str, Any]:
        """Get comprehensive system state information."""
        return {
            "coordinator": {
                "active_workflows": len(self.active_workflows),
                "total_workflows": len(self.workflows)
            },
            "scheduler": self.scheduler.get_agent_statistics(),
            "memory": {
                "total_nodes": len(self.memory_graph.nodes),
                "total_links": len(self.memory_graph.links)
            },
            "tools": {
                "available_tools": self.tool_interface.list_tools()
            },
            "timestamp": datetime.now().isoformat()
        }