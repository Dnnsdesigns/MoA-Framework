"""
Demo script for the MoA (Mixture of Agents) framework.

This script demonstrates how to instantiate and run the MoA system
with various agents working together on a sample project.
"""

import asyncio
import logging
from typing import Dict, Any

from core.coordinator import Coordinator
from core.scheduler import Task, TaskStatus
from core.memory_graph import MemoryType
from registry.agent_registry import AgentRegistry
from registry.model_registry import ModelRegistry
from registry.prompt_registry import PromptRegistry
from utils.logger import setup_logging
from utils.config import Config


async def main():
    """Main demo function."""
    # Setup logging
    setup_logging(level=logging.INFO)
    logger = logging.getLogger("moa_demo")
    
    logger.info("🚀 Starting MoA Framework Demo")
    
    # Initialize components
    logger.info("📦 Initializing MoA components...")
    
    # Load configuration
    config = Config()
    
    # Initialize registries
    agent_registry = AgentRegistry()
    model_registry = ModelRegistry()
    prompt_registry = PromptRegistry()
    
    # Initialize coordinator
    coordinator = Coordinator(
        agent_registry=agent_registry,
        model_registry=model_registry,
        prompt_registry=prompt_registry
    )
    
    logger.info("✅ MoA components initialized successfully")
    
    # Create default agents
    logger.info("🤖 Creating agents...")
    agents = agent_registry.create_default_agents()
    
    for agent_id, agent in agents.items():
        logger.info(f"  ✓ Created {agent.agent_type} agent: {agent_id}")
    
    # Demo 1: Simple workflow
    await demo_simple_workflow(coordinator, logger)
    
    # Demo 2: Complex project workflow
    await demo_complex_workflow(coordinator, logger)
    
    # Demo 3: Agent reflection and learning
    await demo_reflection_workflow(coordinator, logger)
    
    # Show system statistics
    show_system_stats(agent_registry, model_registry, prompt_registry, logger)
    
    logger.info("🎉 MoA Framework Demo completed successfully!")


async def demo_simple_workflow(coordinator: Coordinator, logger: logging.Logger):
    """Demonstrate a simple task workflow."""
    logger.info("\n" + "="*60)
    logger.info("🔄 Demo 1: Simple Workflow")
    logger.info("="*60)
    
    # Create a simple workflow
    workflow_id = await coordinator.create_workflow(
        name="Simple Web App",
        description="Create a basic web application",
        context={
            "project_type": "web_app",
            "technology": "python_flask",
            "requirements": ["user_authentication", "data_persistence"]
        }
    )
    
    logger.info(f"📋 Created workflow: {workflow_id}")
    
    # Add tasks to the workflow
    tasks = [
        Task(
            task_id="task_001",
            name="Architecture Design",
            description="Design the overall architecture for the web application",
            required_agent_type="architect",
            dependencies=[],
            priority=10,
            estimated_duration=30
        ),
        Task(
            task_id="task_002", 
            name="Frontend Development",
            description="Implement the user interface",
            required_agent_type="frontend",
            dependencies=["task_001"],
            priority=8,
            estimated_duration=60
        ),
        Task(
            task_id="task_003",
            name="Backend Development", 
            description="Implement the server-side logic",
            required_agent_type="backend",
            dependencies=["task_001"],
            priority=8,
            estimated_duration=90
        ),
        Task(
            task_id="task_004",
            name="Quality Assurance",
            description="Test the application",
            required_agent_type="qa",
            dependencies=["task_002", "task_003"],
            priority=7,
            estimated_duration=45
        )
    ]
    
    for task in tasks:
        await coordinator.add_task_to_workflow(workflow_id, task)
        logger.info(f"  ➕ Added task: {task.name}")
    
    # Execute the workflow
    logger.info("🚀 Executing workflow...")
    result = await coordinator.execute_workflow(workflow_id)
    
    if result:
        logger.info("✅ Workflow completed successfully")
        
        # Show workflow results
        workflow_status = await coordinator.get_workflow_status(workflow_id)
        completed_tasks = [t for t in workflow_status["tasks"] if t["status"] == TaskStatus.COMPLETED]
        logger.info(f"📊 Completed {len(completed_tasks)}/{len(tasks)} tasks")
    else:
        logger.error("❌ Workflow execution failed")


async def demo_complex_workflow(coordinator: Coordinator, logger: logging.Logger):
    """Demonstrate a complex multi-agent workflow."""
    logger.info("\n" + "="*60)
    logger.info("🔄 Demo 2: Complex Project Workflow")
    logger.info("="*60)
    
    # Create a complex workflow
    workflow_id = await coordinator.create_workflow(
        name="E-commerce Platform",
        description="Build a complete e-commerce platform",
        context={
            "project_type": "e-commerce",
            "scale": "enterprise",
            "technologies": ["microservices", "docker", "kubernetes"],
            "features": ["payment_processing", "inventory_management", "analytics"]
        }
    )
    
    logger.info(f"📋 Created complex workflow: {workflow_id}")
    
    # Create interdependent tasks
    complex_tasks = [
        Task(
            task_id="arch_001",
            name="System Architecture",
            description="Design microservices architecture",
            required_agent_type="architect",
            dependencies=[],
            priority=10,
            estimated_duration=120
        ),
        Task(
            task_id="front_001",
            name="User Interface Design",
            description="Create responsive frontend",
            required_agent_type="frontend", 
            dependencies=["arch_001"],
            priority=8,
            estimated_duration=180
        ),
        Task(
            task_id="back_001",
            name="User Service",
            description="Implement user management microservice",
            required_agent_type="backend",
            dependencies=["arch_001"],
            priority=9,
            estimated_duration=150
        ),
        Task(
            task_id="back_002",
            name="Product Service",
            description="Implement product catalog microservice",
            required_agent_type="backend",
            dependencies=["arch_001"],
            priority=9,
            estimated_duration=160
        ),
        Task(
            task_id="devops_001",
            name="Container Setup",
            description="Create Docker containers and deployment configs",
            required_agent_type="devops",
            dependencies=["back_001", "back_002"],
            priority=7,
            estimated_duration=100
        ),
        Task(
            task_id="qa_001",
            name="Integration Testing",
            description="Test microservices integration",
            required_agent_type="qa",
            dependencies=["front_001", "devops_001"],
            priority=8,
            estimated_duration=120
        ),
        Task(
            task_id="critic_001",
            name="Architecture Review",
            description="Review and critique the implementation",
            required_agent_type="critic",
            dependencies=["qa_001"],
            priority=6,
            estimated_duration=60
        )
    ]
    
    for task in complex_tasks:
        await coordinator.add_task_to_workflow(workflow_id, task)
        logger.info(f"  ➕ Added task: {task.name}")
    
    # Execute with progress monitoring
    logger.info("🚀 Executing complex workflow...")
    
    # Simulate execution with progress updates
    workflow_status = await coordinator.get_workflow_status(workflow_id)
    total_tasks = len(workflow_status["tasks"])
    
    logger.info(f"📊 Starting execution of {total_tasks} tasks...")
    
    # This would normally be the actual execution
    # For demo purposes, we'll simulate progress
    for i, task in enumerate(complex_tasks, 1):
        logger.info(f"  🔧 Executing task {i}/{total_tasks}: {task.name}")
        await asyncio.sleep(0.5)  # Simulate work
    
    logger.info("✅ Complex workflow simulation completed")


async def demo_reflection_workflow(coordinator: Coordinator, logger: logging.Logger):
    """Demonstrate reflection and learning capabilities."""
    logger.info("\n" + "="*60)
    logger.info("🔄 Demo 3: Reflection and Learning")
    logger.info("="*60)
    
    # Create a workflow that includes reflection
    workflow_id = await coordinator.create_workflow(
        name="Learning Demo",
        description="Demonstrate system reflection and learning",
        context={
            "purpose": "learning_demo",
            "focus_areas": ["performance", "collaboration", "effectiveness"]
        }
    )
    
    logger.info(f"📋 Created reflection workflow: {workflow_id}")
    
    # Add memory entries to demonstrate learning
    memory_data = [
        {
            "type": MemoryType.EPISODIC,
            "content": "Successfully completed frontend task with React components",
            "metadata": {"agent_type": "frontend", "success": True, "duration": 45}
        },
        {
            "type": MemoryType.SEMANTIC,
            "content": "Best practice: Use TypeScript for large frontend projects",
            "metadata": {"domain": "frontend", "confidence": 0.9}
        },
        {
            "type": MemoryType.PROCEDURAL,
            "content": "Workflow pattern: Architecture -> Development -> Testing -> Deployment",
            "metadata": {"pattern_type": "workflow", "success_rate": 0.85}
        }
    ]
    
    for memory in memory_data:
        await coordinator.add_memory(
            memory["type"],
            memory["content"],
            metadata=memory["metadata"]
        )
        logger.info(f"  🧠 Added {memory['type'].value} memory")
    
    # Trigger system reflection
    logger.info("🤔 Triggering system reflection...")
    reflection_result = await coordinator.reflect_and_optimize()
    
    if reflection_result:
        logger.info("✅ System reflection completed")
        logger.info(f"  📈 Insights generated: {len(reflection_result.get('insights', []))}")
        logger.info(f"  🔧 Optimizations suggested: {len(reflection_result.get('optimizations', []))}")
        
        # Show some insights
        insights = reflection_result.get('insights', [])[:3]  # Show first 3
        for i, insight in enumerate(insights, 1):
            logger.info(f"  💡 Insight {i}: {insight}")
    else:
        logger.warning("⚠️  System reflection returned no results")
    
    # Query related memories
    logger.info("🔍 Querying related memories...")
    related_memories = await coordinator.get_related_memories("frontend development", limit=3)
    
    for i, memory in enumerate(related_memories, 1):
        logger.info(f"  📚 Memory {i}: {memory.content[:80]}...")


def show_system_stats(
    agent_registry: AgentRegistry,
    model_registry: ModelRegistry, 
    prompt_registry: PromptRegistry,
    logger: logging.Logger
):
    """Display system statistics."""
    logger.info("\n" + "="*60)
    logger.info("📊 System Statistics")
    logger.info("="*60)
    
    # Agent statistics
    agent_stats = agent_registry.get_registry_stats()
    logger.info(f"🤖 Agents: {agent_stats['total_agents']} total")
    for agent_type, count in agent_stats['agents_by_type'].items():
        logger.info(f"  • {agent_type}: {count}")
    
    # Model statistics
    model_stats = model_registry.get_registry_stats()
    logger.info(f"🧠 Models: {model_stats['total_models']} total")
    for provider, count in model_stats['models_by_provider'].items():
        logger.info(f"  • {provider}: {count}")
    
    # Prompt statistics
    prompt_stats = prompt_registry.get_registry_stats()
    logger.info(f"📝 Prompts: {prompt_stats['total_prompts']} total")
    logger.info(f"  • Total usage: {prompt_stats['total_usage']}")
    logger.info(f"  • Average effectiveness: {prompt_stats['average_effectiveness']:.2f}")


if __name__ == "__main__":
    # Run the demo
    asyncio.run(main())