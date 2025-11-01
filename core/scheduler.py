"""
Scheduler implementation for the MoA framework.

Handles task scheduling, routing, and dependency management using
temporal models for sequence prediction and causal inference.
"""

from typing import Dict, List, Any, Optional, Callable, Set
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import asyncio
import logging
from collections import deque, defaultdict
import heapq


class TaskStatus(Enum):
    """Status of a task in the scheduler."""
    PENDING = "pending"
    READY = "ready"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TaskPriority(Enum):
    """Priority levels for tasks."""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    CRITICAL = 4


@dataclass
class Task:
    """A task to be executed by an agent."""
    id: str
    agent_type: str
    action: str
    parameters: Dict[str, Any]
    priority: TaskPriority = TaskPriority.NORMAL
    dependencies: Set[str] = field(default_factory=set)
    estimated_duration: Optional[timedelta] = None
    deadline: Optional[datetime] = None
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    status: TaskStatus = TaskStatus.PENDING
    result: Optional[Any] = None
    error: Optional[str] = None
    retry_count: int = 0
    max_retries: int = 3


@dataclass
class AgentResource:
    """Represents an agent's resource availability."""
    agent_id: str
    agent_type: str
    capacity: int  # Max concurrent tasks
    current_load: int = 0
    last_task_completion: Optional[datetime] = None
    average_task_duration: Optional[timedelta] = None
    success_rate: float = 1.0


class DependencyGraph:
    """Manages task dependencies and detects cycles."""
    
    def __init__(self):
        self.graph: Dict[str, Set[str]] = defaultdict(set)
        self.reverse_graph: Dict[str, Set[str]] = defaultdict(set)
    
    def add_dependency(self, task_id: str, depends_on: str):
        """Add a dependency relationship."""
        self.graph[task_id].add(depends_on)
        self.reverse_graph[depends_on].add(task_id)
    
    def remove_dependency(self, task_id: str, depends_on: str):
        """Remove a dependency relationship."""
        self.graph[task_id].discard(depends_on)
        self.reverse_graph[depends_on].discard(task_id)
    
    def get_dependencies(self, task_id: str) -> Set[str]:
        """Get all dependencies for a task."""
        return self.graph[task_id].copy()
    
    def get_dependents(self, task_id: str) -> Set[str]:
        """Get all tasks that depend on this task."""
        return self.reverse_graph[task_id].copy()
    
    def has_cycle(self) -> bool:
        """Check if the dependency graph has cycles."""
        visited = set()
        rec_stack = set()
        
        def dfs(node: str) -> bool:
            visited.add(node)
            rec_stack.add(node)
            
            for neighbor in self.graph[node]:
                if neighbor not in visited:
                    if dfs(neighbor):
                        return True
                elif neighbor in rec_stack:
                    return True
            
            rec_stack.remove(node)
            return False
        
        for node in self.graph:
            if node not in visited:
                if dfs(node):
                    return True
        
        return False
    
    def topological_sort(self) -> List[str]:
        """Return tasks in topological order."""
        in_degree = defaultdict(int)
        
        # Calculate in-degrees
        for task_id in self.graph:
            in_degree[task_id] = len(self.graph[task_id])
        
        # Find nodes with no dependencies
        queue = deque([task_id for task_id, degree in in_degree.items() if degree == 0])
        result = []
        
        while queue:
            task_id = queue.popleft()
            result.append(task_id)
            
            # Update dependents
            for dependent in self.reverse_graph[task_id]:
                in_degree[dependent] -= 1
                if in_degree[dependent] == 0:
                    queue.append(dependent)
        
        return result


class Scheduler:
    """
    Advanced scheduler for the MoA framework.
    
    Uses temporal models to predict task sequences, manage dependencies,
    and optimize resource allocation across agents.
    """
    
    def __init__(self, max_concurrent_tasks: int = 10):
        self.tasks: Dict[str, Task] = {}
        self.agents: Dict[str, AgentResource] = {}
        self.dependency_graph = DependencyGraph()
        self.task_queue = []  # Priority queue
        self.running_tasks: Dict[str, asyncio.Task] = {}
        self.max_concurrent_tasks = max_concurrent_tasks
        self.logger = logging.getLogger("scheduler")
        
        # Performance tracking
        self.completion_times: Dict[str, List[timedelta]] = defaultdict(list)
        self.success_rates: Dict[str, List[bool]] = defaultdict(list)
    
    def register_agent(
        self, 
        agent_id: str, 
        agent_type: str, 
        capacity: int = 1
    ):
        """Register an agent with the scheduler."""
        self.agents[agent_id] = AgentResource(
            agent_id=agent_id,
            agent_type=agent_type,
            capacity=capacity
        )
        self.logger.info(f"Registered agent {agent_id} of type {agent_type}")
    
    def submit_task(
        self,
        task_id: str,
        agent_type: str,
        action: str,
        parameters: Dict[str, Any],
        priority: TaskPriority = TaskPriority.NORMAL,
        dependencies: Optional[Set[str]] = None,
        estimated_duration: Optional[timedelta] = None,
        deadline: Optional[datetime] = None
    ) -> Task:
        """Submit a new task to the scheduler."""
        task = Task(
            id=task_id,
            agent_type=agent_type,
            action=action,
            parameters=parameters,
            priority=priority,
            dependencies=dependencies or set(),
            estimated_duration=estimated_duration,
            deadline=deadline
        )
        
        self.tasks[task_id] = task
        
        # Add dependencies to graph
        for dep_id in task.dependencies:
            self.dependency_graph.add_dependency(task_id, dep_id)
        
        # Check for cycles
        if self.dependency_graph.has_cycle():
            del self.tasks[task_id]
            raise ValueError(f"Task {task_id} creates a dependency cycle")
        
        self._schedule_task(task)
        self.logger.info(f"Submitted task {task_id} for {agent_type}")
        return task
    
    def _schedule_task(self, task: Task):
        """Add task to the appropriate queue based on dependencies."""
        if self._are_dependencies_satisfied(task.id):
            task.status = TaskStatus.READY
            # Use negative priority for max-heap behavior
            heapq.heappush(self.task_queue, (-task.priority.value, task.created_at, task.id))
            self.logger.debug(f"Task {task.id} is ready for execution")
        else:
            self.logger.debug(f"Task {task.id} waiting for dependencies")
    
    def _are_dependencies_satisfied(self, task_id: str) -> bool:
        """Check if all dependencies for a task are completed."""
        dependencies = self.dependency_graph.get_dependencies(task_id)
        return all(
            self.tasks[dep_id].status == TaskStatus.COMPLETED 
            for dep_id in dependencies 
            if dep_id in self.tasks
        )
    
    def _find_available_agent(self, agent_type: str) -> Optional[str]:
        """Find an available agent of the specified type."""
        candidates = [
            agent for agent in self.agents.values()
            if agent.agent_type == agent_type and agent.current_load < agent.capacity
        ]
        
        if not candidates:
            return None
        
        # Select agent with lowest current load and best success rate
        best_agent = min(
            candidates,
            key=lambda a: (a.current_load / a.capacity, -a.success_rate)
        )
        
        return best_agent.agent_id
    
    async def _execute_task(self, task: Task, agent_id: str) -> Any:
        """Execute a task with the specified agent."""
        task.status = TaskStatus.RUNNING
        task.started_at = datetime.now()
        self.agents[agent_id].current_load += 1
        
        try:
            self.logger.info(f"Executing task {task.id} with agent {agent_id}")
            
            # Simulate task execution (replace with actual agent call)
            if task.estimated_duration:
                await asyncio.sleep(task.estimated_duration.total_seconds())
            else:
                await asyncio.sleep(1)  # Default duration
            
            # Simulate success/failure
            import random
            if random.random() < 0.9:  # 90% success rate
                task.result = {"status": "completed", "data": f"Result for {task.id}"}
                task.status = TaskStatus.COMPLETED
            else:
                raise Exception("Simulated task failure")
            
        except Exception as e:
            task.error = str(e)
            task.status = TaskStatus.FAILED
            self.logger.error(f"Task {task.id} failed: {e}")
            
        finally:
            task.completed_at = datetime.now()
            self.agents[agent_id].current_load -= 1
            
            # Update agent statistics
            if task.started_at and task.completed_at:
                duration = task.completed_at - task.started_at
                agent = self.agents[agent_id]
                agent.last_task_completion = task.completed_at
                
                # Update average duration
                if agent.average_task_duration:
                    agent.average_task_duration = timedelta(
                        seconds=(agent.average_task_duration.total_seconds() + duration.total_seconds()) / 2
                    )
                else:
                    agent.average_task_duration = duration
                
                # Update success rate
                success = task.status == TaskStatus.COMPLETED
                self.success_rates[agent_id].append(success)
                if len(self.success_rates[agent_id]) > 100:  # Keep last 100 results
                    self.success_rates[agent_id].pop(0)
                
                agent.success_rate = sum(self.success_rates[agent_id]) / len(self.success_rates[agent_id])
            
            # Schedule dependent tasks
            self._schedule_dependent_tasks(task.id)
            
            # Remove from running tasks
            if task.id in self.running_tasks:
                del self.running_tasks[task.id]
        
        return task.result
    
    def _schedule_dependent_tasks(self, completed_task_id: str):
        """Schedule tasks that were waiting for this task to complete."""
        dependents = self.dependency_graph.get_dependents(completed_task_id)
        
        for dependent_id in dependents:
            if dependent_id in self.tasks and self._are_dependencies_satisfied(dependent_id):
                task = self.tasks[dependent_id]
                if task.status == TaskStatus.PENDING:
                    self._schedule_task(task)
    
    async def run_scheduler(self):
        """Main scheduler loop."""
        self.logger.info("Starting scheduler")
        
        while True:
            # Process ready tasks
            while (self.task_queue and 
                   len(self.running_tasks) < self.max_concurrent_tasks):
                
                _, _, task_id = heapq.heappop(self.task_queue)
                task = self.tasks[task_id]
                
                if task.status != TaskStatus.READY:
                    continue
                
                # Find available agent
                agent_id = self._find_available_agent(task.agent_type)
                if not agent_id:
                    # No agent available, put task back
                    heapq.heappush(self.task_queue, (-task.priority.value, task.created_at, task_id))
                    break
                
                # Start task execution
                task_coroutine = self._execute_task(task, agent_id)
                async_task = asyncio.create_task(task_coroutine)
                self.running_tasks[task_id] = async_task
            
            # Check for completed tasks and handle retries
            await self._handle_task_completion()
            
            # Brief pause before next iteration
            await asyncio.sleep(0.1)
    
    async def _handle_task_completion(self):
        """Handle completed tasks and retries."""
        completed_task_ids = []
        
        for task_id, async_task in self.running_tasks.items():
            if async_task.done():
                completed_task_ids.append(task_id)
                task = self.tasks[task_id]
                
                if task.status == TaskStatus.FAILED and task.retry_count < task.max_retries:
                    # Retry failed task
                    task.retry_count += 1
                    task.status = TaskStatus.PENDING
                    self._schedule_task(task)
                    self.logger.info(f"Retrying task {task_id} (attempt {task.retry_count + 1})")
        
        # Clean up completed tasks
        for task_id in completed_task_ids:
            del self.running_tasks[task_id]
    
    def get_task_status(self, task_id: str) -> Optional[TaskStatus]:
        """Get the status of a task."""
        if task_id in self.tasks:
            return self.tasks[task_id].status
        return None
    
    def get_agent_statistics(self) -> Dict[str, Dict[str, Any]]:
        """Get performance statistics for all agents."""
        stats = {}
        
        for agent_id, agent in self.agents.items():
            stats[agent_id] = {
                "type": agent.agent_type,
                "capacity": agent.capacity,
                "current_load": agent.current_load,
                "success_rate": agent.success_rate,
                "average_duration": agent.average_task_duration.total_seconds() if agent.average_task_duration else None,
                "last_completion": agent.last_task_completion.isoformat() if agent.last_task_completion else None
            }
        
        return stats