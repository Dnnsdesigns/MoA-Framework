# MoA Framework - Mixture of Agents

A modular, reflective, temporally-aware multi-agent system for complex task orchestration and collaborative problem-solving.

## 🚀 Overview

The MoA (Mixture of Agents) framework is an advanced multi-agent system designed to tackle complex projects through intelligent agent coordination, temporal memory management, and reflective learning. It provides a robust foundation for building AI-powered applications that require multiple specialized agents working together.

## 🏗️ Architecture

### Core Components

1. **Coordinator Layer** (`core/coordinator.py`)
   - Central orchestration of workflows and agent interactions
   - Workflow management and execution
   - System-wide reflection and optimization

2. **Temporal Memory Graph** (`core/memory_graph.py`)
   - Time-weighted memory storage with causal relationships
   - Support for episodic, semantic, procedural, and reflective memory types
   - Memory decay and relevance scoring

3. **Advanced Scheduler** (`core/scheduler.py`)
   - Dependency-aware task scheduling
   - Resource allocation and optimization
   - Concurrent execution management

4. **Tool Interface Layer** (`core/tool_interface.py`)
   - Unified interface for external tools (GitHub, Docker, etc.)
   - Extensible tool management system

### Agent Layer

Specialized agents with distinct capabilities:

- **ArchitectAgent** - System design and architecture planning
- **FrontendAgent** - User interface development and design
- **BackendAgent** - Server-side logic and API development
- **DevOpsAgent** - Deployment, infrastructure, and automation
- **QAAgent** - Testing, quality assurance, and validation
- **CriticAgent** - Code review and improvement suggestions
- **ReflectorAgent** - System analysis and learning optimization

### Registry System

- **AgentRegistry** (`registry/agent_registry.py`) - Agent lifecycle management
- **ModelRegistry** (`registry/model_registry.py`) - AI model configuration and selection
- **PromptRegistry** (`registry/prompt_registry.py`) - Prompt template management and optimization

### Utilities

- **PromptLoader** (`utils/prompt_loader.py`) - Template loading and substitution
- **Logger** (`utils/logger.py`) - Structured logging system
- **Config** (`utils/config.py`) - Configuration management

## 📁 Project Structure

```
MoA/
├── core/                   # Core framework components
│   ├── __init__.py
│   ├── coordinator.py      # Main orchestration layer
│   ├── memory_graph.py     # Temporal memory management
│   ├── scheduler.py        # Task scheduling and execution
│   └── tool_interface.py   # External tool integration
├── agents/                 # Agent implementations
│   ├── __init__.py
│   ├── base.py            # Abstract base agent class
│   ├── architect.py       # Architecture and design agent
│   ├── frontend.py        # Frontend development agent
│   ├── backend.py         # Backend development agent
│   ├── devops.py          # DevOps and infrastructure agent
│   ├── qa.py              # Quality assurance agent
│   ├── critic.py          # Code review and critique agent
│   └── reflector.py       # Learning and reflection agent
├── prompts/               # System prompts for each agent
│   ├── architect_prompt.txt
│   ├── frontend_prompt.txt
│   ├── backend_prompt.txt
│   ├── devops_prompt.txt
│   ├── qa_prompt.txt
│   ├── critic_prompt.txt
│   └── reflector_prompt.txt
├── registry/              # Component registries
│   ├── __init__.py
│   ├── agent_registry.py  # Agent management
│   ├── model_registry.py  # AI model management
│   └── prompt_registry.py # Prompt template management
├── utils/                 # Utility modules
│   ├── __init__.py
│   ├── prompt_loader.py   # Prompt file management
│   ├── logger.py          # Logging configuration
│   └── config.py          # System configuration
├── demo.py               # Demonstration script
├── requirements.txt      # Python dependencies
└── README.md            # This file
```

## 🛠️ Installation

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd MoA
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables:**
   ```bash
   # For OpenAI models
   export OPENAI_API_KEY="your-openai-api-key"
   
   # For Anthropic models  
   export ANTHROPIC_API_KEY="your-anthropic-api-key"
   
   # Optional: Custom configuration
   export MOA_CONFIG_PATH="/path/to/config.yaml"
   ```

## 🚀 Quick Start

### Basic Usage

```python
import asyncio
from core.coordinator import Coordinator
from registry.agent_registry import AgentRegistry
from registry.model_registry import ModelRegistry
from registry.prompt_registry import PromptRegistry

async def main():
    # Initialize registries
    agent_registry = AgentRegistry()
    model_registry = ModelRegistry()
    prompt_registry = PromptRegistry()
    
    # Create coordinator
    coordinator = Coordinator(
        agent_registry=agent_registry,
        model_registry=model_registry,
        prompt_registry=prompt_registry
    )
    
    # Create agents
    agents = agent_registry.create_default_agents()
    
    # Create a workflow
    workflow_id = await coordinator.create_workflow(
        name="Sample Project",
        description="A sample project workflow",
        context={"project_type": "web_app"}
    )
    
    # Add tasks
    from core.scheduler import Task
    
    task = Task(
        task_id="task_001",
        name="Design Architecture",
        description="Design the system architecture",
        required_agent_type="architect",
        priority=10
    )
    
    await coordinator.add_task_to_workflow(workflow_id, task)
    
    # Execute workflow
    result = await coordinator.execute_workflow(workflow_id)
    print(f"Workflow completed: {result}")

# Run the example
asyncio.run(main())
```

### Running the Demo

```bash
python demo.py
```

The demo script showcases:
- Simple workflow execution
- Complex multi-agent coordination
- Reflection and learning capabilities
- System statistics and monitoring

## 🎯 Key Features

### 1. **Intelligent Task Scheduling**
- Dependency-aware task execution
- Resource optimization and allocation
- Parallel processing capabilities

### 2. **Temporal Memory Management**
- Time-weighted memory decay
- Causal relationship tracking
- Multi-type memory storage (episodic, semantic, procedural, reflective)

### 3. **Agent Specialization**
- Domain-specific agent capabilities
- Customizable system prompts
- State management and coordination

### 4. **Reflective Learning**
- System-wide performance analysis
- Continuous improvement through reflection
- Pattern recognition and optimization

### 5. **Extensible Architecture**
- Plugin-based tool integration
- Configurable model selection
- Template-based prompt management

## 🔧 Configuration

### System Configuration (`config.yaml`)

```yaml
system:
  log_level: INFO
  max_concurrent_tasks: 10
  memory_decay_factor: 0.95
  
agents:
  default_timeout: 300
  max_retries: 3
  
models:
  default_provider: openai
  fallback_model: gpt-3.5-turbo
  
workflows:
  auto_reflection: true
  save_intermediate_results: true
```

### Environment Variables

- `MOA_CONFIG_PATH` - Path to configuration file
- `MOA_LOG_LEVEL` - Logging level (DEBUG, INFO, WARNING, ERROR)
- `MOA_PROMPTS_DIR` - Custom prompts directory
- `OPENAI_API_KEY` - OpenAI API key
- `ANTHROPIC_API_KEY` - Anthropic API key

## 📊 Monitoring and Analytics

### Agent Performance
```python
# Get agent statistics
agent_stats = agent_registry.get_registry_stats()
print(f"Total agents: {agent_stats['total_agents']}")
print(f"Active agents: {agent_stats['agents_by_state']['active']}")
```

### Memory Analytics
```python
# Query memory patterns
related_memories = await coordinator.get_related_memories(
    query="frontend development",
    memory_types=[MemoryType.PROCEDURAL, MemoryType.SEMANTIC]
)
```

### Workflow Insights
```python
# Get workflow status
status = await coordinator.get_workflow_status(workflow_id)
print(f"Completed tasks: {status['completed_tasks']}")
print(f"Total duration: {status['total_duration']}")
```

## 🧪 Testing

Run the test suite:
```bash
# Unit tests
python -m pytest tests/

# Integration tests
python -m pytest tests/integration/

# Demo with verbose output
python demo.py --verbose
```

## 🛡️ Best Practices

### 1. **Agent Design**
- Keep agents focused on specific domains
- Use clear, detailed system prompts
- Implement proper error handling

### 2. **Memory Management**
- Regular memory cleanup for long-running systems
- Appropriate decay factors for different memory types
- Structured metadata for efficient querying

### 3. **Workflow Design**
- Clear task dependencies
- Realistic time estimates
- Proper priority setting

### 4. **Performance**
- Monitor resource usage
- Use appropriate concurrency limits
- Implement request rate limiting for external APIs

## 🚧 Development Roadmap

- [ ] **Enhanced Tool Integration** - Support for more external tools
- [ ] **Multi-Model Support** - Better model selection and fallbacks
- [ ] **Advanced Analytics** - Detailed performance metrics and insights
- [ ] **Web Interface** - GUI for workflow management and monitoring
- [ ] **Distributed Execution** - Multi-node agent coordination
- [ ] **Plugin System** - Custom agent and tool plugins

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes and add tests
4. Commit your changes: `git commit -am 'Add new feature'`
5. Push to the branch: `git push origin feature-name`
6. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

- **Documentation**: [Wiki](https://github.com/your-repo/MoA/wiki)
- **Issues**: [GitHub Issues](https://github.com/your-repo/MoA/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-repo/MoA/discussions)

## 🙏 Acknowledgments

- OpenAI for GPT models and API
- Anthropic for Claude models
- The open-source community for inspiring this architecture

---

**MoA Framework** - *Empowering intelligent multi-agent collaboration* 🤖✨