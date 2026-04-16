"""
Problem Statement Configuration Management

Provides configuration-driven adaptation for different hackathon problem statements.
Allows quick switching between domains, AI solutions, and configurations.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from enum import Enum
import json
from pathlib import Path

class ProblemDomain(Enum):
    MANUFACTURING = "manufacturing"
    HEALTHCARE = "healthcare"
    FINANCE = "finance"
    RETAIL = "retail"
    EDUCATION = "education"
    LOGISTICS = "logistics"
    ENERGY = "energy"
    AGRICULTURE = "agriculture"

class AISolutionType(Enum):
    RAG = "rag"
    PREDICTION = "prediction"
    CLASSIFICATION = "classification"
    OPTIMIZATION = "optimization"
    ANOMALY_DETECTION = "anomaly_detection"
    RECOMMENDATION = "recommendation"

@dataclass
class SolutionConfig:
    """Configuration for a specific AI solution"""
    solution_type: AISolutionType
    name: str
    enabled: bool = True
    priority: int = 1
    config: Dict[str, Any] = field(default_factory=dict)
    
@dataclass
class ProblemStatementConfig:
    """Complete configuration for a problem statement"""
    name: str
    domain: ProblemDomain
    description: str
    solutions: List[SolutionConfig] = field(default_factory=list)
    data_sources: List[str] = field(default_factory=list)
    ui_components: List[str] = field(default_factory=list)
    evaluation_metrics: List[str] = field(default_factory=list)
    custom_settings: Dict[str, Any] = field(default_factory=dict)

class ProblemConfigManager:
    """Manages problem statement configurations"""
    
    def __init__(self, config_dir: str = "configs"):
        self.config_dir = Path(config_dir)
        self.config_dir.mkdir(exist_ok=True)
        self._configs: Dict[str, ProblemStatementConfig] = {}
        self._active_config: Optional[str] = None
        self._load_default_configs()
    
    def _load_default_configs(self):
        """Load default problem statement configurations"""
        
        # Manufacturing Deviation Management (existing)
        manufacturing_config = ProblemStatementConfig(
            name="manufacturing_deviation",
            domain=ProblemDomain.MANUFACTURING,
            description="Manufacturing deviation management with AI-powered compliance and risk assessment",
            solutions=[
                SolutionConfig(
                    solution_type=AISolutionType.RAG,
                    name="rag_compliance_assistant",
                    enabled=True,
                    priority=1,
                    config={
                        "namespace": "fssai",
                        "top_k": 5,
                        "prompt_template": "compliance_assistant"
                    }
                ),
                SolutionConfig(
                    solution_type=AISolutionType.PREDICTION,
                    name="risk_prediction_agent",
                    enabled=True,
                    priority=2,
                    config={
                        "prediction_type": "classification",
                        "time_horizon": 7,
                        "confidence_threshold": 0.8
                    }
                ),
                SolutionConfig(
                    solution_type=AISolutionType.CLASSIFICATION,
                    name="deviation_classifier",
                    enabled=True,
                    priority=2,
                    config={
                        "classification_type": "risk_classification",
                        "confidence_threshold": 0.7
                    }
                )
            ],
            data_sources=["manufacturing_sops", "fssai_regulations", "historical_deviations"],
            ui_components=["deviation_form", "approval_dashboard", "compliance_chat"],
            evaluation_metrics=["risk_accuracy", "compliance_coverage", "processing_time"],
            custom_settings={
                "workflow_stages": ["draft", "review", "approval", "implementation"],
                "risk_levels": ["low", "medium", "high", "critical"],
                "approval_chains": {
                    "low": ["supervisor"],
                    "medium": ["supervisor", "quality_manager"],
                    "high": ["supervisor", "quality_manager", "plant_manager"],
                    "critical": ["supervisor", "quality_manager", "plant_manager", "compliance_officer"]
                }
            }
        )
        
        # Healthcare Patient Management
        healthcare_config = ProblemStatementConfig(
            name="healthcare_patient_management",
            domain=ProblemDomain.HEALTHCARE,
            description="AI-powered patient management with predictive analytics and decision support",
            solutions=[
                SolutionConfig(
                    solution_type=AISolutionType.PREDICTION,
                    name="patient_risk_predictor",
                    enabled=True,
                    priority=1,
                    config={
                        "prediction_type": "classification",
                        "time_horizon": 30,
                        "confidence_threshold": 0.85
                    }
                ),
                SolutionConfig(
                    solution_type=AISolutionType.RAG,
                    name="medical_knowledge_assistant",
                    enabled=True,
                    priority=2,
                    config={
                        "namespace": "medical_guidelines",
                        "top_k": 3,
                        "prompt_template": "medical_assistant"
                    }
                ),
                SolutionConfig(
                    solution_type=AISolutionType.CLASSIFICATION,
                    name="symptom_classifier",
                    enabled=True,
                    priority=2,
                    config={
                        "classification_type": "text_classification",
                        "confidence_threshold": 0.8
                    }
                )
            ],
            data_sources=["patient_records", "medical_guidelines", "clinical_trials"],
            ui_components=["patient_dashboard", "risk_assessment", "treatment_planner"],
            evaluation_metrics=["prediction_accuracy", "patient_outcomes", "readmission_rate"],
            custom_settings={
                "risk_categories": ["low", "medium", "high", "critical"],
                "care_pathways": ["emergency", "urgent", "routine", "preventive"],
                "alert_thresholds": {
                    "vital_signs": 0.9,
                    "medication_adherence": 0.7,
                    "readmission_risk": 0.8
                }
            }
        )
        
        # Finance Risk Assessment
        finance_config = ProblemStatementConfig(
            name="finance_risk_assessment",
            domain=ProblemDomain.FINANCE,
            description="AI-powered financial risk assessment and fraud detection",
            solutions=[
                SolutionConfig(
                    solution_type=AISolutionType.ANOMALY_DETECTION,
                    name="fraud_detector",
                    enabled=True,
                    priority=1,
                    config={
                        "prediction_type": "anomaly_detection",
                        "confidence_threshold": 0.9
                    }
                ),
                SolutionConfig(
                    solution_type=AISolutionType.PREDICTION,
                    name="credit_risk_predictor",
                    enabled=True,
                    priority=2,
                    config={
                        "prediction_type": "classification",
                        "time_horizon": 90,
                        "confidence_threshold": 0.8
                    }
                ),
                SolutionConfig(
                    solution_type=AISolutionType.OPTIMIZATION,
                    name="portfolio_optimizer",
                    enabled=True,
                    priority=3,
                    config={
                        "optimization_type": "cost_optimization",
                        "objective": "minimize_risk"
                    }
                )
            ],
            data_sources=["transaction_data", "credit_reports", "market_data"],
            ui_components=["risk_dashboard", "fraud_alerts", "portfolio_analyzer"],
            evaluation_metrics=["fraud_detection_rate", "risk_prediction_accuracy", "portfolio_performance"],
            custom_settings={
                "risk_levels": ["minimal", "low", "medium", "high", "extreme"],
                "transaction_types": ["deposit", "withdrawal", "transfer", "payment"],
                "fraud_indicators": ["unusual_amount", "strange_location", "rapid_transactions"]
            }
        )
        
        # Retail Inventory Optimization
        retail_config = ProblemStatementConfig(
            name="retail_inventory_optimization",
            domain=ProblemDomain.RETAIL,
            description="AI-powered inventory management and demand forecasting",
            solutions=[
                SolutionConfig(
                    solution_type=AISolutionType.PREDICTION,
                    name="demand_forecaster",
                    enabled=True,
                    priority=1,
                    config={
                        "prediction_type": "time_series",
                        "time_horizon": 14,
                        "confidence_threshold": 0.75
                    }
                ),
                SolutionConfig(
                    solution_type=AISolutionType.OPTIMIZATION,
                    name="inventory_optimizer",
                    enabled=True,
                    priority=2,
                    config={
                        "optimization_type": "resource_allocation",
                        "objective": "minimize_cost"
                    }
                ),
                SolutionConfig(
                    solution_type=AISolutionType.RECOMMENDATION,
                    name="product_recommender",
                    enabled=True,
                    priority=3,
                    config={
                        "recommendation_type": "collaborative_filtering",
                        "top_n": 10
                    }
                )
            ],
            data_sources=["sales_data", "inventory_levels", "customer_behavior"],
            ui_components=["inventory_dashboard", "demand_forecast", "recommender_interface"],
            evaluation_metrics=["forecast_accuracy", "inventory_turnover", "stockout_rate"],
            custom_settings={
                "product_categories": ["electronics", "clothing", "groceries", "home_goods"],
                "seasonality_factors": ["holiday", "weather", "economic"],
                "reorder_points": {"critical": 0.1, "standard": 0.2, "bulk": 0.3}
            }
        )
        
        # Register all configurations
        self._configs["manufacturing_deviation"] = manufacturing_config
        self._configs["healthcare_patient_management"] = healthcare_config
        self._configs["finance_risk_assessment"] = finance_config
        self._configs["retail_inventory_optimization"] = retail_config
        
        # Set manufacturing as default (existing system)
        self._active_config = "manufacturing_deviation"
    
    def register_config(self, config: ProblemStatementConfig):
        """Register a new problem statement configuration"""
        self._configs[config.name] = config
    
    def get_config(self, name: str) -> Optional[ProblemStatementConfig]:
        """Get configuration by name"""
        return self._configs.get(name)
    
    def set_active_config(self, name: str) -> bool:
        """Set active configuration"""
        if name in self._configs:
            self._active_config = name
            return True
        return False
    
    def get_active_config(self) -> Optional[ProblemStatementConfig]:
        """Get current active configuration"""
        if self._active_config:
            return self._configs.get(self._active_config)
        return None
    
    def list_configs(self) -> List[str]:
        """List all available configurations"""
        return list(self._configs.keys())
    
    def get_configs_by_domain(self, domain: ProblemDomain) -> List[ProblemStatementConfig]:
        """Get configurations by domain"""
        return [config for config in self._configs.values() if config.domain == domain]
    
    def get_enabled_solutions(self, config_name: Optional[str] = None) -> List[SolutionConfig]:
        """Get enabled solutions for a configuration"""
        config = self._configs.get(config_name or self._active_config or "")
        if config:
            return [sol for sol in config.solutions if sol.enabled]
        return []
    
    def save_config(self, config_name: str, file_path: Optional[str] = None):
        """Save configuration to file"""
        config = self._configs.get(config_name)
        if not config:
            raise ValueError(f"Configuration '{config_name}' not found")
        
        if not file_path:
            file_path = self.config_dir / f"{config_name}.json"
        
        # Convert to serializable format
        config_dict = {
            "name": config.name,
            "domain": config.domain.value,
            "description": config.description,
            "solutions": [
                {
                    "solution_type": sol.solution_type.value,
                    "name": sol.name,
                    "enabled": sol.enabled,
                    "priority": sol.priority,
                    "config": sol.config
                }
                for sol in config.solutions
            ],
            "data_sources": config.data_sources,
            "ui_components": config.ui_components,
            "evaluation_metrics": config.evaluation_metrics,
            "custom_settings": config.custom_settings
        }
        
        with open(file_path, 'w') as f:
            json.dump(config_dict, f, indent=2)
    
    def load_config(self, file_path: str) -> str:
        """Load configuration from file"""
        with open(file_path, 'r') as f:
            config_dict = json.load(f)
        
        # Reconstruct configuration
        solutions = [
            SolutionConfig(
                solution_type=AISolutionType(sol["solution_type"]),
                name=sol["name"],
                enabled=sol["enabled"],
                priority=sol["priority"],
                config=sol["config"]
            )
            for sol in config_dict["solutions"]
        ]
        
        config = ProblemStatementConfig(
            name=config_dict["name"],
            domain=ProblemDomain(config_dict["domain"]),
            description=config_dict["description"],
            solutions=solutions,
            data_sources=config_dict["data_sources"],
            ui_components=config_dict["ui_components"],
            evaluation_metrics=config_dict["evaluation_metrics"],
            custom_settings=config_dict["custom_settings"]
        )
        
        self._configs[config.name] = config
        return config.name

# Global configuration manager
config_manager = ProblemConfigManager()

def get_config_manager() -> ProblemConfigManager:
    """Get the global configuration manager"""
    return config_manager

def get_active_config() -> Optional[ProblemStatementConfig]:
    """Get the current active configuration"""
    return config_manager.get_active_config()

def switch_problem_statement(config_name: str) -> bool:
    """Switch to a different problem statement configuration"""
    return config_manager.set_active_config(config_name)
