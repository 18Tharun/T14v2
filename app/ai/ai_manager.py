"""
Enhanced AI Manager for Hackathon Solutions

Integrates all AI solutions (RAG, Prediction, Classification, Optimization)
with configuration-driven adaptation for different problem statements.
"""

from typing import Any, Dict, List, Optional, Union
from dataclasses import dataclass
import logging
from pathlib import Path

from app.ai.solution_registry import get_solution_registry, SolutionType
from app.ai.prediction_agent import PredictionAgent
from app.ai.classification_engine import ClassificationEngine
from app.ai.optimization_engine import OptimizationEngine
from app.rag.rag_graph import build_rag_graph, prompts_from_file
from app.ai.llm_factory import build_chat_llm, build_embeddings
from app.core.settings import get_settings
from app.core.problem_config import get_active_config, SolutionConfig as ProblemSolutionConfig

# Import existing RAG components
from app.rag.pinecone_store import build_pinecone_store, build_retriever

logger = logging.getLogger(__name__)

@dataclass
class AIResult:
    """Standard result format for all AI operations"""
    success: bool
    data: Dict[str, Any]
    error_message: Optional[str] = None
    solution_type: Optional[str] = None
    confidence: Optional[float] = None
    execution_time: Optional[float] = None

class EnhancedAIManager:
    """Enhanced AI Manager with multiple solution types"""
    
    def __init__(self):
        self.settings = get_settings()
        self.solution_registry = get_solution_registry()
        self.llm = None
        self.embeddings = None
        self.rag_graph = None
        self.vector_store = None
        self._initialized = False
        self._solution_instances = {}
    
    def initialize(self):
        """Initialize all AI components"""
        if self._initialized:
            return
        
        try:
            # Initialize LLM and embeddings
            self.llm = build_chat_llm(self.settings)
            self.embeddings = build_embeddings(self.settings)
            
            # Initialize RAG components
            self.vector_store = build_pinecone_store(self.settings)
            retriever = build_retriever(self.vector_store, self.settings.rag_top_k)
            
            # Build RAG graph
            try:
                prompts = prompts_from_file("prompts/compliance_assistant.prompt.txt")
            except FileNotFoundError:
                prompts = None
            self.rag_graph = build_rag_graph(llm=self.llm, retriever=retriever, prompts=prompts)
            
            # Register all solutions
            self._register_solutions()
            
            self._initialized = True
            logger.info("Enhanced AI Manager initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize AI Manager: {e}")
            raise
    
    def _register_solutions(self):
        """Register all AI solutions"""
        # Solutions are automatically registered via decorators
        # But we can add any additional registration here
        pass
    
    def process_request(self, request_type: str, input_data: Dict[str, Any], **kwargs) -> AIResult:
        """Process AI request with appropriate solution"""
        if not self._initialized:
            self.initialize()
        
        try:
            # Get active configuration
            active_config = get_active_config()
            if not active_config:
                return AIResult(
                    success=False,
                    data={},
                    error_message="No active problem configuration found"
                )
            
            # Find appropriate solution
            solution = self._find_solution(request_type, active_config)
            if not solution:
                return AIResult(
                    success=False,
                    data={},
                    error_message=f"No solution found for request type: {request_type}"
                )
            
            # Process with solution
            import time
            start_time = time.time()
            
            if solution.solution_type.value == "rag":
                result = self._process_rag_request(input_data, solution, **kwargs)
            else:
                result = self._process_solution_request(solution, input_data, **kwargs)
            
            execution_time = time.time() - start_time
            result.execution_time = execution_time
            
            return result
            
        except Exception as e:
            logger.error(f"Error processing request: {e}")
            return AIResult(
                success=False,
                data={},
                error_message=str(e)
            )
    
    def _find_solution(self, request_type: str, active_config) -> Optional[ProblemSolutionConfig]:
        """Find solution for request type"""
        # Map request types to solution types
        request_mapping = {
            "compliance_query": "rag",
            "risk_assessment": "prediction",
            "deviation_classification": "classification",
            "resource_optimization": "optimization",
            "anomaly_detection": "prediction",
            "sentiment_analysis": "classification",
            "demand_forecasting": "prediction",
            "document_classification": "classification"
        }
        
        solution_type = request_mapping.get(request_type)
        if not solution_type:
            return None
        
        # Find enabled solution of this type
        for solution in active_config.solutions:
            if solution.enabled and solution.solution_type.value == solution_type:
                return solution
        
        return None
    
    def _process_rag_request(self, input_data: Dict[str, Any], solution: ProblemSolutionConfig, **kwargs) -> AIResult:
        """Process RAG request"""
        try:
            question = input_data.get("question", "")
            if not question:
                return AIResult(
                    success=False,
                    data={},
                    error_message="Question is required for RAG requests"
                )
            
            # Process with RAG graph
            result = self.rag_graph.invoke({"question": question})
            
            return AIResult(
                success=True,
                data={
                    "answer": result.get("answer", ""),
                    "retrieved_docs": len(result.get("retrieved_docs", [])),
                    "sources": [doc.metadata.get("source", "") for doc in result.get("retrieved_docs", [])]
                },
                solution_type="rag",
                confidence=0.8  # Default confidence for RAG
            )
            
        except Exception as e:
            return AIResult(
                success=False,
                data={},
                error_message=f"RAG processing error: {str(e)}",
                solution_type="rag"
            )
    
    def _process_solution_request(self, solution: ProblemSolutionConfig, input_data: Dict[str, Any], **kwargs) -> AIResult:
        """Process request with registered solution"""
        try:
            # Get solution instance
            solution_instance = self.solution_registry.get_solution(solution.name, solution.config)
            
            # Process request
            result = solution_instance.process(input_data)
            
            # Extract confidence if available
            confidence = None
            if "confidence_scores" in result:
                # Use average confidence or primary confidence
                scores = result["confidence_scores"]
                if isinstance(scores, dict):
                    confidence = max(scores.values()) if scores else None
                elif isinstance(scores, list):
                    confidence = sum(scores) / len(scores) if scores else None
            
            return AIResult(
                success=True,
                data=result,
                solution_type=solution.solution_type.value,
                confidence=confidence
            )
            
        except Exception as e:
            return AIResult(
                success=False,
                data={},
                error_message=f"Solution processing error: {str(e)}",
                solution_type=solution.solution_type.value
            )
    
    def get_available_solutions(self) -> List[Dict[str, Any]]:
        """Get list of available solutions"""
        if not self._initialized:
            self.initialize()
        
        active_config = get_active_config()
        if not active_config:
            return []
        
        solutions = []
        for solution in active_config.solutions:
            if solution.enabled:
                solutions.append({
                    "name": solution.name,
                    "type": solution.solution_type.value,
                    "priority": solution.priority,
                    "config": solution.config
                })
        
        return solutions
    
    def get_solution_info(self, solution_name: str) -> Optional[Dict[str, Any]]:
        """Get detailed information about a solution"""
        if not self._initialized:
            self.initialize()
        
        try:
            solution_instance = self.solution_registry.get_solution(solution_name, {})
            info = solution_instance.get_solution_info()
            
            return {
                "name": info.name,
                "type": info.solution_type.value,
                "description": info.description,
                "version": info.version,
                "required_params": info.required_params,
                "optional_params": info.optional_params,
                "input_schema": info.input_schema,
                "output_schema": info.output_schema
            }
            
        except Exception as e:
            logger.error(f"Error getting solution info: {e}")
            return None
    
    def validate_input(self, solution_name: str, input_data: Dict[str, Any]) -> bool:
        """Validate input data for a solution"""
        if not self._initialized:
            self.initialize()
        
        try:
            solution_instance = self.solution_registry.get_solution(solution_name, {})
            return solution_instance.validate_input(input_data)
            
        except Exception as e:
            logger.error(f"Input validation error: {e}")
            return False
    
    def get_supported_request_types(self) -> List[str]:
        """Get list of supported request types"""
        return [
            "compliance_query",
            "risk_assessment", 
            "deviation_classification",
            "resource_optimization",
            "anomaly_detection",
            "sentiment_analysis",
            "demand_forecasting",
            "document_classification"
        ]
    
    def batch_process(self, requests: List[Dict[str, Any]]) -> List[AIResult]:
        """Process multiple requests in batch"""
        results = []
        for request in requests:
            request_type = request.get("type")
            input_data = request.get("data", {})
            result = self.process_request(request_type, input_data)
            results.append(result)
        
        return results

# Global AI manager instance
ai_manager = EnhancedAIManager()

def get_ai_manager() -> EnhancedAIManager:
    """Get the global AI manager instance"""
    return ai_manager
