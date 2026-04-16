"""
Modular AI Solution Registry for Hackathon Adaptability

This registry allows pluggable AI solutions that can be easily configured
for different problem statements during hackathons.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Type
from enum import Enum

class SolutionType(Enum):
    RAG = "rag"
    PREDICTION = "prediction"
    CLASSIFICATION = "classification"
    OPTIMIZATION = "optimization"
    ANOMALY_DETECTION = "anomaly_detection"
    RECOMMENDATION = "recommendation"

@dataclass
class SolutionConfig:
    """Configuration schema for AI solutions"""
    solution_type: SolutionType
    name: str
    description: str
    version: str
    required_params: List[str]
    optional_params: Dict[str, Any]
    input_schema: Dict[str, Any]
    output_schema: Dict[str, Any]

class AISolution(ABC):
    """Base class for all AI solutions"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        # Only validate config if it's provided (not during registration)
        if self.config:
            self.validate_config()
    
    @abstractmethod
    def get_solution_info(self) -> SolutionConfig:
        """Return solution configuration and metadata"""
        pass
    
    @abstractmethod
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process input data and return results"""
        pass
    
    @abstractmethod
    def validate_input(self, input_data: Dict[str, Any]) -> bool:
        """Validate input data against schema"""
        pass
    
    def validate_config(self) -> bool:
        """Validate solution configuration"""
        required = self.get_solution_info().required_params
        for param in required:
            if param not in self.config:
                raise ValueError(f"Missing required parameter: {param}")
        return True
    
    def get_config_schema(self) -> Dict[str, Any]:
        """Get configuration schema for this solution"""
        info = self.get_solution_info()
        return {
            "type": info.solution_type.value,
            "name": info.name,
            "description": info.description,
            "required_params": info.required_params,
            "optional_params": info.optional_params
        }

class SolutionRegistry:
    """Registry for managing AI solutions"""
    
    def __init__(self):
        self._solutions: Dict[str, Type[AISolution]] = {}
        self._instances: Dict[str, AISolution] = {}
    
    def register(self, solution_class: Type[AISolution]) -> None:
        """Register a new AI solution"""
        # Create temporary instance to get info
        temp_instance = solution_class({})
        info = temp_instance.get_solution_info()
        self._solutions[info.name] = solution_class
    
    def get_solution(self, name: str, config: Dict[str, Any]) -> AISolution:
        """Get configured solution instance"""
        if name not in self._solutions:
            raise ValueError(f"Solution '{name}' not registered")
        
        cache_key = f"{name}:{hash(str(config))}"
        if cache_key not in self._instances:
            self._instances[cache_key] = self._solutions[name](config)
        
        return self._instances[cache_key]
    
    def list_solutions(self) -> List[SolutionConfig]:
        """List all registered solutions"""
        solutions = []
        for solution_class in self._solutions.values():
            temp_instance = solution_class({})
            solutions.append(temp_instance.get_solution_info())
        return solutions
    
    def get_solutions_by_type(self, solution_type: SolutionType) -> List[SolutionConfig]:
        """Get solutions by type"""
        return [s for s in self.list_solutions() if s.solution_type == solution_type]

# Global registry instance
registry = SolutionRegistry()

def register_solution(solution_class: Type[AISolution]) -> None:
    """Decorator for registering solutions"""
    registry.register(solution_class)
    return solution_class

def get_solution_registry() -> SolutionRegistry:
    """Get the global solution registry"""
    return registry
