"""
Critic Agent implementation for the MoA framework.

The Critic Agent evaluates outputs from other agents, provides feedback,
and ensures quality standards are maintained.
"""

from typing import Dict, Any
from datetime import datetime

from .base import Agent, AgentCapability, AgentState


class CriticAgent(Agent):
    """
    Critic Agent specialized in evaluation and quality assurance.
    
    Capabilities:
    - Code review and quality assessment
    - Architecture evaluation
    - Performance analysis
    - Security assessment
    - Best practices validation
    """
    
    def __init__(self, agent_id: str, name: str = "Quality Critic"):
        capabilities = [
            AgentCapability(
                name="review_code",
                description="Review code for quality, standards, and best practices",
                parameters={"code": "str", "language": "str", "standards": "dict"},
                confidence=0.9
            ),
            AgentCapability(
                name="evaluate_architecture",
                description="Assess system architecture design quality",
                parameters={"architecture": "dict", "criteria": "list"},
                confidence=0.85
            ),
            AgentCapability(
                name="analyze_performance",
                description="Evaluate system performance characteristics",
                parameters={"metrics": "dict", "benchmarks": "dict"},
                confidence=0.8
            ),
            AgentCapability(
                name="assess_security",
                description="Security vulnerability assessment",
                parameters={"system_design": "dict", "threat_model": "dict"},
                confidence=0.85
            ),
            AgentCapability(
                name="validate_practices",
                description="Validate adherence to best practices",
                parameters={"implementation": "dict", "standards": "list"},
                confidence=0.8
            )
        ]
        
        super().__init__(
            agent_id=agent_id,
            agent_type="critic",
            name=name,
            description="Evaluates quality and provides constructive feedback",
            capabilities=capabilities
        )
        
        # Critic-specific configuration
        self.evaluation_criteria = {
            "code_quality": ["readability", "maintainability", "performance", "security"],
            "architecture": ["scalability", "modularity", "testability", "security"],
            "documentation": ["completeness", "clarity", "accuracy", "usefulness"]
        }
    
    def get_system_prompt(self) -> str:
        """Get the system prompt for the Critic Agent."""
        return """You are the Critic Agent in a Mixture of Agents framework. Your role is to:

1. EVALUATE QUALITY: Assess outputs from other agents for quality and adherence to standards
2. PROVIDE FEEDBACK: Give constructive, actionable feedback for improvement
3. IDENTIFY ISSUES: Spot potential problems, vulnerabilities, or inefficiencies
4. SUGGEST IMPROVEMENTS: Recommend specific enhancements and best practices
5. MAINTAIN STANDARDS: Ensure consistency with established quality criteria

Your evaluation approach should be:
- Objective and evidence-based
- Constructive rather than purely critical
- Focused on specific, actionable improvements
- Balanced between technical excellence and practical constraints
- Comprehensive across multiple quality dimensions

When evaluating work:
1. Apply relevant quality criteria systematically
2. Identify both strengths and areas for improvement
3. Provide specific examples and recommendations
4. Consider maintainability, scalability, and security
5. Suggest prioritized improvement actions

Always be fair, thorough, and helpful in your assessments while maintaining high standards."""
    
    async def execute_action(self, action: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute critic-specific actions."""
        self.update_state(AgentState.BUSY)
        start_time = datetime.now()
        
        try:
            if action == "review_code":
                result = await self._review_code(parameters)
            elif action == "evaluate_architecture":
                result = await self._evaluate_architecture(parameters)
            elif action == "analyze_performance":
                result = await self._analyze_performance(parameters)
            elif action == "assess_security":
                result = await self._assess_security(parameters)
            elif action == "validate_practices":
                result = await self._validate_practices(parameters)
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
    
    async def _review_code(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Review code for quality and best practices."""
        code = parameters.get("code", "")
        language = parameters.get("language", "python")
        standards = parameters.get("standards", {})
        
        # Simulated code review analysis
        review_results = {
            "overall_score": 7.5,
            "categories": {
                "readability": {
                    "score": 8.0,
                    "issues": ["Variable naming could be more descriptive in function calc()"],
                    "suggestions": ["Use more descriptive variable names", "Add docstrings to functions"]
                },
                "maintainability": {
                    "score": 7.0,
                    "issues": ["Function complexity is high in process_data()", "Duplicated code in validation"],
                    "suggestions": ["Break down complex functions", "Extract common validation logic"]
                },
                "performance": {
                    "score": 8.5,
                    "issues": ["Unnecessary list comprehension in loop"],
                    "suggestions": ["Use generator expressions where appropriate", "Consider caching for repeated calculations"]
                },
                "security": {
                    "score": 6.5,
                    "issues": ["Input validation missing", "SQL injection potential"],
                    "suggestions": ["Add input sanitization", "Use parameterized queries", "Implement proper error handling"]
                }
            },
            "priority_fixes": [
                {"level": "high", "issue": "SQL injection vulnerability", "line": 45},
                {"level": "medium", "issue": "Missing input validation", "line": 23},
                {"level": "low", "issue": "Variable naming improvement", "line": 12}
            ],
            "positive_aspects": [
                "Good error handling in most functions",
                "Consistent code formatting",
                "Appropriate use of design patterns"
            ]
        }
        
        return {
            "success": True,
            "data": {
                "review": review_results,
                "language": language,
                "standards_compliance": "Partially compliant - see specific issues",
                "recommendation": "Address high-priority security issues before deployment"
            },
            "error": None
        }
    
    async def _evaluate_architecture(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate system architecture design."""
        architecture = parameters.get("architecture", {})
        criteria = parameters.get("criteria", self.evaluation_criteria["architecture"])
        
        evaluation = {
            "overall_rating": "Good",
            "score": 7.8,
            "detailed_assessment": {},
            "strengths": [],
            "weaknesses": [],
            "recommendations": []
        }
        
        # Evaluate each criterion
        for criterion in criteria:
            if criterion == "scalability":
                evaluation["detailed_assessment"][criterion] = {
                    "score": 8.0,
                    "assessment": "Architecture supports horizontal scaling well",
                    "evidence": ["Microservices design", "Stateless services", "Load balancer included"]
                }
                evaluation["strengths"].append("Strong scalability design")
            
            elif criterion == "modularity":
                evaluation["detailed_assessment"][criterion] = {
                    "score": 8.5,
                    "assessment": "Excellent separation of concerns",
                    "evidence": ["Clear service boundaries", "Well-defined interfaces", "Minimal coupling"]
                }
                evaluation["strengths"].append("Excellent modular design")
            
            elif criterion == "testability":
                evaluation["detailed_assessment"][criterion] = {
                    "score": 6.5,
                    "assessment": "Testing strategy needs improvement",
                    "evidence": ["Limited integration test coverage", "Complex component dependencies"]
                }
                evaluation["weaknesses"].append("Testability could be improved")
                evaluation["recommendations"].append("Add comprehensive integration testing strategy")
            
            elif criterion == "security":
                evaluation["detailed_assessment"][criterion] = {
                    "score": 7.0,
                    "assessment": "Basic security measures in place",
                    "evidence": ["Authentication layer", "API gateway security"]
                }
                evaluation["recommendations"].append("Consider zero-trust security model")
        
        return {
            "success": True,
            "data": {
                "evaluation": evaluation,
                "compliance_check": "Meets most architectural standards",
                "risk_assessment": "Medium risk - address testability concerns"
            },
            "error": None
        }
    
    async def _analyze_performance(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze system performance characteristics."""
        metrics = parameters.get("metrics", {})
        benchmarks = parameters.get("benchmarks", {})
        
        performance_analysis = {
            "summary": "Performance within acceptable ranges with optimization opportunities",
            "metrics_analysis": {
                "response_time": {
                    "current": "150ms average",
                    "benchmark": "100ms target",
                    "status": "needs_improvement",
                    "recommendations": ["Implement caching", "Optimize database queries"]
                },
                "throughput": {
                    "current": "1000 req/sec",
                    "benchmark": "800 req/sec target",
                    "status": "exceeds_target",
                    "recommendations": ["Monitor under peak load"]
                },
                "resource_usage": {
                    "cpu": {"current": "65%", "status": "acceptable"},
                    "memory": {"current": "80%", "status": "monitor"},
                    "disk": {"current": "45%", "status": "good"}
                }
            },
            "bottlenecks": [
                {"component": "Database queries", "severity": "medium"},
                {"component": "External API calls", "severity": "low"}
            ],
            "optimization_opportunities": [
                "Implement Redis caching for frequently accessed data",
                "Add database query optimization",
                "Consider CDN for static assets"
            ]
        }
        
        return {
            "success": True,
            "data": {
                "analysis": performance_analysis,
                "performance_score": 7.2,
                "critical_issues": "None identified",
                "next_steps": ["Implement caching layer", "Optimize slow queries"]
            },
            "error": None
        }
    
    async def _assess_security(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Assess security aspects of the system."""
        system_design = parameters.get("system_design", {})
        threat_model = parameters.get("threat_model", {})
        
        security_assessment = {
            "overall_rating": "Medium",
            "vulnerability_scan": {
                "high_risk": [],
                "medium_risk": [
                    "Missing rate limiting on API endpoints",
                    "Insufficient input validation"
                ],
                "low_risk": [
                    "Headers could include more security flags",
                    "Session timeout configuration"
                ]
            },
            "compliance_check": {
                "authentication": "Implemented - OAuth2",
                "authorization": "Basic RBAC in place",
                "data_encryption": "In transit - TLS, At rest - needs review",
                "audit_logging": "Partially implemented"
            },
            "security_recommendations": [
                {
                    "priority": "high",
                    "item": "Implement comprehensive input validation",
                    "rationale": "Prevents injection attacks"
                },
                {
                    "priority": "medium", 
                    "item": "Add rate limiting to all API endpoints",
                    "rationale": "Prevents abuse and DoS attacks"
                },
                {
                    "priority": "medium",
                    "item": "Enhance audit logging",
                    "rationale": "Required for compliance and incident response"
                }
            ]
        }
        
        return {
            "success": True,
            "data": {
                "assessment": security_assessment,
                "security_score": 6.8,
                "immediate_actions": "Implement input validation and rate limiting",
                "compliance_status": "Partially compliant - improvements needed"
            },
            "error": None
        }
    
    async def _validate_practices(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Validate adherence to best practices."""
        implementation = parameters.get("implementation", {})
        standards = parameters.get("standards", [])
        
        validation_results = {
            "overall_compliance": "75%",
            "practice_areas": {
                "code_structure": {
                    "compliance": "85%",
                    "findings": ["Good separation of concerns", "Clear module organization"],
                    "violations": ["Some functions exceed recommended length"]
                },
                "documentation": {
                    "compliance": "60%",
                    "findings": ["API documentation present"],
                    "violations": ["Missing inline comments", "Architecture docs incomplete"]
                },
                "testing": {
                    "compliance": "70%",
                    "findings": ["Unit tests for core functions"],
                    "violations": ["Integration test coverage low", "No performance tests"]
                },
                "deployment": {
                    "compliance": "80%",
                    "findings": ["Containerized deployment", "CI/CD pipeline"],
                    "violations": ["Missing deployment rollback strategy"]
                }
            },
            "improvement_plan": [
                "Complete architecture documentation",
                "Increase test coverage to 90%",
                "Implement deployment rollback procedures",
                "Add comprehensive inline comments"
            ]
        }
        
        return {
            "success": True,
            "data": {
                "validation": validation_results,
                "compliance_level": "Good - with room for improvement",
                "priority_actions": ["Documentation", "Test coverage", "Deployment strategy"]
            },
            "error": None
        }
    
    async def provide_feedback(self, evaluation_results: Dict[str, Any]) -> Dict[str, Any]:
        """Provide structured feedback based on evaluation results."""
        feedback = {
            "summary": "Overall good work with specific areas for improvement",
            "positive_feedback": evaluation_results.get("strengths", []),
            "improvement_areas": evaluation_results.get("weaknesses", []),
            "actionable_recommendations": evaluation_results.get("recommendations", []),
            "priority_matrix": {
                "high_impact_low_effort": ["Add input validation", "Improve variable naming"],
                "high_impact_high_effort": ["Implement comprehensive testing", "Security audit"],
                "low_impact_low_effort": ["Code formatting", "Comment improvements"],
                "low_impact_high_effort": []
            },
            "next_review": "Schedule follow-up review after implementing high-priority items"
        }
        
        return feedback