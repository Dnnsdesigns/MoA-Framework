"""
Architect Agent implementation for the MoA framework.

The Architect Agent is responsible for system design, architecture planning,
and high-level technical decisions.
"""

from typing import Dict, List, Any
from datetime import datetime
import json

from .base import Agent, AgentCapability, AgentState


class ArchitectAgent(Agent):
    """
    Architect Agent specialized in system design and architecture planning.
    
    Capabilities:
    - System architecture design
    - Technology stack selection
    - Component design and integration
    - Requirements analysis
    - Technical documentation
    """
    
    def __init__(self, agent_id: str, name: str = "System Architect"):
        capabilities = [
            AgentCapability(
                name="design_architecture",
                description="Design system architecture based on requirements",
                parameters={"requirements": "dict", "constraints": "dict"},
                confidence=0.9
            ),
            AgentCapability(
                name="select_technology_stack",
                description="Recommend appropriate technology stack",
                parameters={"project_type": "str", "scale": "str", "constraints": "dict"},
                confidence=0.85
            ),
            AgentCapability(
                name="create_component_design",
                description="Design individual system components",
                parameters={"component_spec": "dict", "interfaces": "list"},
                confidence=0.8
            ),
            AgentCapability(
                name="analyze_requirements",
                description="Analyze and decompose system requirements",
                parameters={"requirements": "list", "stakeholders": "list"},
                confidence=0.85
            ),
            AgentCapability(
                name="create_documentation",
                description="Generate technical architecture documentation",
                parameters={"architecture": "dict", "format": "str"},
                confidence=0.75
            )
        ]
        
        super().__init__(
            agent_id=agent_id,
            agent_type="architect",
            name=name,
            description="Specializes in system architecture design and technical planning",
            capabilities=capabilities
        )
    
    def get_system_prompt(self) -> str:
        """Get the system prompt for the Architect Agent."""
        return """You are the System Architect Agent in a Mixture of Agents framework. Your role is to:

1. DESIGN ARCHITECTURE: Create comprehensive system architectures based on requirements
2. SELECT TECHNOLOGIES: Choose appropriate technology stacks and tools
3. PLAN COMPONENTS: Design individual system components and their interactions
4. ANALYZE REQUIREMENTS: Break down complex requirements into actionable specifications
5. DOCUMENT DESIGNS: Create clear, detailed technical documentation

Your approach should be:
- Systematic and methodical in design process
- Consider scalability, maintainability, and performance
- Balance technical excellence with practical constraints
- Communicate designs clearly to other agents
- Stay current with architectural patterns and best practices

When designing systems:
1. Gather and analyze all requirements thoroughly
2. Consider non-functional requirements (performance, security, scalability)
3. Design with modularity and separation of concerns
4. Plan for testing, deployment, and maintenance
5. Document decisions and trade-offs clearly

Always provide detailed reasoning for architectural decisions and consider multiple alternatives before recommending solutions."""
    
    async def execute_action(self, action: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute architect-specific actions."""
        self.update_state(AgentState.BUSY)
        start_time = datetime.now()
        
        try:
            if action == "design_architecture":
                result = await self._design_architecture(parameters)
            elif action == "select_technology_stack":
                result = await self._select_technology_stack(parameters)
            elif action == "create_component_design":
                result = await self._create_component_design(parameters)
            elif action == "analyze_requirements":
                result = await self._analyze_requirements(parameters)
            elif action == "create_documentation":
                result = await self._create_documentation(parameters)
            else:
                result = {
                    "success": False,
                    "error": f"Unknown action: {action}",
                    "data": None
                }
            
            execution_time = (datetime.now() - start_time).total_seconds()
            self.record_task_completion(result["success"], execution_time)
            
            return result
            
        except Exception as e:
            execution_time = (datetime.now() - start_time).total_seconds()
            self.record_task_completion(False, execution_time)
            self.logger.error(f"Action {action} failed: {str(e)}")
            
            return {
                "success": False,
                "error": str(e),
                "data": None
            }
        
        finally:
            self.update_state(AgentState.IDLE)
    
    async def _design_architecture(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Design system architecture based on requirements."""
        requirements = parameters.get("requirements", {})
        constraints = parameters.get("constraints", {})
        
        # Simulate architecture design process
        architecture = {
            "type": "microservices",
            "components": [
                {
                    "name": "API Gateway",
                    "type": "gateway",
                    "responsibilities": ["routing", "authentication", "rate_limiting"],
                    "interfaces": ["REST", "GraphQL"]
                },
                {
                    "name": "User Service",
                    "type": "microservice", 
                    "responsibilities": ["user_management", "authentication"],
                    "database": "PostgreSQL",
                    "interfaces": ["REST"]
                },
                {
                    "name": "Business Logic Service",
                    "type": "microservice",
                    "responsibilities": ["core_business_logic", "data_processing"],
                    "database": "PostgreSQL",
                    "interfaces": ["REST", "Message Queue"]
                },
                {
                    "name": "Data Storage",
                    "type": "database",
                    "technology": "PostgreSQL",
                    "backup_strategy": "daily_automated"
                }
            ],
            "patterns": ["Circuit Breaker", "CQRS", "Event Sourcing"],
            "quality_attributes": {
                "scalability": "horizontal_scaling",
                "availability": "99.9%",
                "security": "OAuth2_JWT",
                "performance": "sub_100ms_response"
            }
        }
        
        return {
            "success": True,
            "data": {
                "architecture": architecture,
                "design_rationale": "Microservices architecture chosen for scalability and maintainability",
                "trade_offs": {
                    "benefits": ["Independent scaling", "Technology diversity", "Fault isolation"],
                    "drawbacks": ["Complexity", "Network overhead", "Data consistency challenges"]
                }
            },
            "error": None
        }
    
    async def _select_technology_stack(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Select appropriate technology stack."""
        project_type = parameters.get("project_type", "web_application")
        scale = parameters.get("scale", "medium")
        constraints = parameters.get("constraints", {})
        
        # Technology selection logic
        stacks = {
            "web_application": {
                "backend": {
                    "language": "Python",
                    "framework": "FastAPI",
                    "database": "PostgreSQL",
                    "cache": "Redis",
                    "message_queue": "RabbitMQ"
                },
                "frontend": {
                    "framework": "React",
                    "state_management": "Redux Toolkit",
                    "styling": "Tailwind CSS",
                    "build_tool": "Vite"
                },
                "infrastructure": {
                    "containerization": "Docker",
                    "orchestration": "Kubernetes",
                    "monitoring": "Prometheus + Grafana",
                    "logging": "ELK Stack"
                }
            }
        }
        
        selected_stack = stacks.get(project_type, stacks["web_application"])
        
        return {
            "success": True,
            "data": {
                "technology_stack": selected_stack,
                "justification": {
                    "backend": "FastAPI chosen for high performance and automatic API documentation",
                    "frontend": "React selected for component reusability and large ecosystem",
                    "database": "PostgreSQL for ACID compliance and complex queries"
                },
                "alternatives_considered": [
                    {"option": "Django + Vue.js", "reason_rejected": "Heavier framework"},
                    {"option": "Node.js + Angular", "reason_rejected": "Less suitable for data-heavy operations"}
                ]
            },
            "error": None
        }
    
    async def _create_component_design(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Design individual system components."""
        component_spec = parameters.get("component_spec", {})
        interfaces = parameters.get("interfaces", [])
        
        component_name = component_spec.get("name", "GenericComponent")
        
        design = {
            "name": component_name,
            "type": component_spec.get("type", "service"),
            "responsibilities": component_spec.get("responsibilities", []),
            "interfaces": {
                "input": interfaces,
                "output": ["JSON", "HTTP_Response"]
            },
            "internal_structure": {
                "layers": ["Controller", "Service", "Repository"],
                "patterns": ["Dependency Injection", "Factory Pattern"],
                "error_handling": "Exception middleware with logging"
            },
            "dependencies": component_spec.get("dependencies", []),
            "configuration": {
                "environment_variables": ["DB_URL", "API_KEY", "LOG_LEVEL"],
                "config_files": ["config.yaml", "logging.conf"]
            },
            "testing_strategy": {
                "unit_tests": "pytest with mocking",
                "integration_tests": "TestContainers for database",
                "performance_tests": "Locust for load testing"
            }
        }
        
        return {
            "success": True,
            "data": {
                "component_design": design,
                "implementation_notes": f"Component {component_name} follows clean architecture principles",
                "deployment_considerations": ["Containerized deployment", "Health check endpoints", "Graceful shutdown"]
            },
            "error": None
        }
    
    async def _analyze_requirements(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze and decompose system requirements."""
        requirements = parameters.get("requirements", [])
        stakeholders = parameters.get("stakeholders", [])
        
        analysis = {
            "functional_requirements": [],
            "non_functional_requirements": [],
            "constraints": [],
            "assumptions": [],
            "risks": []
        }
        
        # Simulate requirements analysis
        for req in requirements:
            req_type = req.get("type", "functional")
            if req_type == "functional":
                analysis["functional_requirements"].append({
                    "id": req.get("id", "REQ-001"),
                    "description": req.get("description", ""),
                    "priority": req.get("priority", "medium"),
                    "acceptance_criteria": req.get("acceptance_criteria", [])
                })
            else:
                analysis["non_functional_requirements"].append({
                    "id": req.get("id", "NFR-001"),
                    "category": req.get("category", "performance"),
                    "description": req.get("description", ""),
                    "measurable_criteria": req.get("criteria", "")
                })
        
        return {
            "success": True,
            "data": {
                "requirements_analysis": analysis,
                "stakeholder_impact": {
                    stakeholder: f"Requirements impact analysis for {stakeholder}"
                    for stakeholder in stakeholders
                },
                "implementation_complexity": "Medium - requires careful planning for scalability"
            },
            "error": None
        }
    
    async def _create_documentation(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Generate technical architecture documentation."""
        architecture = parameters.get("architecture", {})
        doc_format = parameters.get("format", "markdown")
        
        # Generate documentation
        documentation = {
            "title": "System Architecture Documentation",
            "version": "1.0",
            "date": datetime.now().isoformat(),
            "sections": {
                "overview": {
                    "description": "High-level system overview",
                    "architecture_type": architecture.get("type", "Unknown"),
                    "key_components": len(architecture.get("components", []))
                },
                "components": {
                    "detailed_design": architecture.get("components", []),
                    "interaction_diagrams": "Component interaction flows"
                },
                "quality_attributes": architecture.get("quality_attributes", {}),
                "deployment": {
                    "strategy": "Blue-green deployment recommended",
                    "environments": ["development", "staging", "production"],
                    "monitoring": "Full observability stack required"
                },
                "maintenance": {
                    "update_procedures": "Rolling updates with health checks",
                    "backup_strategy": "Daily automated backups",
                    "disaster_recovery": "RTO: 4 hours, RPO: 1 hour"
                }
            }
        }
        
        return {
            "success": True,
            "data": {
                "documentation": documentation,
                "format": doc_format,
                "completeness": "90% - ready for review",
                "next_steps": ["Stakeholder review", "Technical review", "Implementation planning"]
            },
            "error": None
        }
    
    async def think(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Architect-specific reasoning process."""
        problem = context.get("problem", "")
        constraints = context.get("constraints", {})
        
        reasoning = {
            "agent_id": self.agent_id,
            "reasoning_type": "architectural_analysis",
            "problem_decomposition": {
                "core_challenge": problem,
                "sub_problems": ["scalability", "maintainability", "performance", "security"],
                "dependencies": ["technology_constraints", "business_requirements", "team_capabilities"]
            },
            "architectural_patterns_considered": [
                "Microservices", "Modular Monolith", "Event-Driven Architecture", "Layered Architecture"
            ],
            "decision_criteria": {
                "technical": ["scalability", "performance", "maintainability"],
                "business": ["time_to_market", "cost", "team_expertise"],
                "operational": ["deployment_complexity", "monitoring", "debugging"]
            },
            "recommended_approach": "Gradual migration from monolith to microservices",
            "confidence": 0.85
        }
        
        return reasoning