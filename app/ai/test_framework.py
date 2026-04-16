"""
Testing Framework for AI Solutions

Provides validation and testing capabilities for all AI solutions
to ensure they work correctly for different problem statements.
"""

from typing import Any, Dict, List, Optional, Tuple
import json
import time
from dataclasses import dataclass
from pathlib import Path
import logging

from app.ai.ai_manager import get_ai_manager, AIResult
from app.core.problem_config import get_active_config

logger = logging.getLogger(__name__)

@dataclass
class TestCase:
    """Test case definition"""
    name: str
    request_type: str
    input_data: Dict[str, Any]
    expected_output: Optional[Dict[str, Any]] = None
    validation_rules: Optional[Dict[str, Any]] = None
    description: str = ""

@dataclass
class TestResult:
    """Test execution result"""
    test_name: str
    passed: bool
    actual_output: Dict[str, Any]
    expected_output: Optional[Dict[str, Any]
    error_message: Optional[str] = None
    execution_time: float = 0.0
    confidence: Optional[float] = None

@dataclass
class TestSuite:
    """Collection of test cases"""
    name: str
    description: str
    test_cases: List[TestCase] = None
    
    def __post_init__(self):
        if self.test_cases is None:
            self.test_cases = []

class AITestFramework:
    """Testing framework for AI solutions"""
    
    def __init__(self):
        self.ai_manager = get_ai_manager()
        self.test_suites: Dict[str, TestSuite] = {}
        self._load_default_test_suites()
    
    def _load_default_test_suites(self):
        """Load default test suites for different problem statements"""
        
        # Manufacturing Deviation Test Suite
        manufacturing_tests = TestSuite(
            name="manufacturing_deviation",
            description="Tests for manufacturing deviation management system",
            test_cases=[
                TestCase(
                    name="compliance_query_basic",
                    request_type="compliance_query",
                    input_data={"question": "What are the temperature requirements for food processing?"},
                    expected_output={"answer_contains": ["temperature", "processing", "requirement"]},
                    validation_rules={"min_confidence": 0.7, "max_response_time": 5.0}
                ),
                TestCase(
                    name="risk_assessment_high",
                    request_type="risk_assessment",
                    input_data={
                        "historical_data": [1.0, 1.2, 1.5, 1.8, 2.1],
                        "target_variable": "temperature_deviation",
                        "context": {"process": "pasteurization"}
                    },
                    expected_output={"prediction_class": ["high_risk", "medium_risk"]},
                    validation_rules={"min_confidence": 0.8}
                ),
                TestCase(
                    name="deviation_classification_critical",
                    request_type="deviation_classification",
                    input_data={
                        "text": "CRITICAL: Temperature exceeded safety limits by 15 degrees. Immediate shutdown required.",
                        "metadata": {"severity": "critical", "system": "pasteurization"}
                    },
                    expected_output={"predicted_class": "high_risk"},
                    validation_rules={"min_confidence": 0.9}
                ),
                TestCase(
                    name="resource_optimization_efficiency",
                    request_type="resource_optimization",
                    input_data={
                        "resources": {"labor": 100, "equipment": 50, "materials": 200},
                        "demands": [
                            {"id": "order1", "resources": {"labor": 20, "equipment": 10}, "priority": 1},
                            {"id": "order2", "resources": {"labor": 30, "equipment": 15}, "priority": 2}
                        ]
                    },
                    validation_rules={"has_optimal_solution": True}
                )
            ]
        )
        
        # Healthcare Patient Management Test Suite
        healthcare_tests = TestSuite(
            name="healthcare_patient_management",
            description="Tests for healthcare patient management system",
            test_cases=[
                TestCase(
                    name="patient_risk_prediction",
                    request_type="risk_assessment",
                    input_data={
                        "historical_data": [120, 125, 130, 135, 140],
                        "target_variable": "blood_pressure",
                        "context": {"patient_age": 65, "comorbidities": ["diabetes", "hypertension"]}
                    },
                    expected_output={"prediction_class": ["high_risk", "medium_risk"]},
                    validation_rules={"min_confidence": 0.85}
                ),
                TestCase(
                    name="medical_knowledge_query",
                    request_type="compliance_query",
                    input_data={"question": "What are the treatment guidelines for type 2 diabetes?"},
                    expected_output={"answer_contains": ["diabetes", "treatment", "guideline"]},
                    validation_rules={"min_confidence": 0.8}
                ),
                TestCase(
                    name="symptom_classification",
                    request_type="document_classification",
                    input_data={
                        "text": "Patient presents with chest pain, shortness of breath, and dizziness. Symptoms started 2 hours ago.",
                        "metadata": {"patient_id": "12345", "visit_type": "emergency"}
                    },
                    expected_output={"predicted_class": "high_risk"},
                    validation_rules={"min_confidence": 0.9}
                )
            ]
        )
        
        # Finance Risk Assessment Test Suite
        finance_tests = TestSuite(
            name="finance_risk_assessment",
            description="Tests for finance risk assessment system",
            test_cases=[
                TestCase(
                    name="fraud_detection",
                    request_type="anomaly_detection",
                    input_data={
                        "historical_data": [100, 150, 200, 180, 220, 5000],  # Anomaly at the end
                        "target_variable": "transaction_amount",
                        "context": {"account_type": "checking", "customer_segment": "retail"}
                    },
                    expected_output={"predictions": ["anomaly_detected"]},
                    validation_rules={"min_confidence": 0.9}
                ),
                TestCase(
                    name="credit_risk_assessment",
                    request_type="risk_assessment",
                    input_data={
                        "historical_data": [700, 720, 710, 730, 715],
                        "target_variable": "credit_score",
                        "context": {"income": 75000, "debt_to_income": 0.3}
                    },
                    expected_output={"prediction_class": "low_risk"},
                    validation_rules={"min_confidence": 0.8}
                ),
                TestCase(
                    name="portfolio_optimization",
                    request_type="resource_optimization",
                    input_data={
                        "resources": {"stocks": 100000, "bonds": 50000, "cash": 25000},
                        "demands": [
                            {"id": "growth", "resources": {"stocks": 60000}, "priority": 1},
                            {"id": "income", "resources": {"bonds": 40000}, "priority": 2}
                        ]
                    },
                    validation_rules={"has_optimal_solution": True}
                )
            ]
        )
        
        # Retail Inventory Test Suite
        retail_tests = TestSuite(
            name="retail_inventory_optimization",
            description="Tests for retail inventory optimization system",
            test_cases=[
                TestCase(
                    name="demand_forecasting",
                    request_type="demand_forecasting",
                    input_data={
                        "historical_data": [100, 120, 110, 130, 125, 140],
                        "target_variable": "product_demand",
                        "context": {"product_category": "electronics", "season": "holiday"}
                    },
                    validation_rules={"has_predictions": True, "min_confidence": 0.7}
                ),
                TestCase(
                    name="inventory_optimization",
                    request_type="resource_optimization",
                    input_data={
                        "resources": {"warehouse_space": 1000, "budget": 50000},
                        "demands": [
                            {"id": "product_a", "resources": {"warehouse_space": 200}, "priority": 1},
                            {"id": "product_b", "resources": {"warehouse_space": 150}, "priority": 2}
                        ]
                    },
                    validation_rules={"has_optimal_solution": True}
                ),
                TestCase(
                    name="product_recommendation",
                    request_type="document_classification",
                    input_data={
                        "text": "Customer bought laptop, mouse, and keyboard. Looking for accessories.",
                        "metadata": {"customer_id": "cust123", "category": "electronics"}
                    },
                    expected_output={"predicted_class": "technical"},
                    validation_rules={"min_confidence": 0.8}
                )
            ]
        )
        
        # Register all test suites
        self.test_suites["manufacturing_deviation"] = manufacturing_tests
        self.test_suites["healthcare_patient_management"] = healthcare_tests
        self.test_suites["finance_risk_assessment"] = finance_tests
        self.test_suites["retail_inventory_optimization"] = retail_tests
    
    def run_test_suite(self, suite_name: str) -> List[TestResult]:
        """Run all tests in a test suite"""
        if suite_name not in self.test_suites:
            raise ValueError(f"Test suite '{suite_name}' not found")
        
        suite = self.test_suites[suite_name]
        results = []
        
        logger.info(f"Running test suite: {suite_name}")
        
        for test_case in suite.test_cases:
            result = self.run_single_test(test_case)
            results.append(result)
        
        return results
    
    def run_single_test(self, test_case: TestCase) -> TestResult:
        """Run a single test case"""
        start_time = time.time()
        
        try:
            # Execute AI request
            ai_result = self.ai_manager.process_request(
                test_case.request_type,
                test_case.input_data
            )
            
            execution_time = time.time() - start_time
            
            # Validate result
            passed = self._validate_test_result(test_case, ai_result)
            
            return TestResult(
                test_name=test_case.name,
                passed=passed,
                actual_output=ai_result.data,
                expected_output=test_case.expected_output,
                execution_time=execution_time,
                confidence=ai_result.confidence,
                error_message=ai_result.error_message if not ai_result.success else None
            )
            
        except Exception as e:
            execution_time = time.time() - start_time
            logger.error(f"Test execution error: {e}")
            
            return TestResult(
                test_name=test_case.name,
                passed=False,
                actual_output={},
                expected_output=test_case.expected_output,
                error_message=str(e),
                execution_time=execution_time
            )
    
    def _validate_test_result(self, test_case: TestCase, ai_result: AIResult) -> bool:
        """Validate test result against expected output and validation rules"""
        if not ai_result.success:
            return False
        
        # Check validation rules
        if test_case.validation_rules:
            if not self._check_validation_rules(test_case.validation_rules, ai_result):
                return False
        
        # Check expected output
        if test_case.expected_output:
            if not self._check_expected_output(test_case.expected_output, ai_result.data):
                return False
        
        return True
    
    def _check_validation_rules(self, rules: Dict[str, Any], ai_result: AIResult) -> bool:
        """Check validation rules"""
        # Check minimum confidence
        if "min_confidence" in rules:
            if ai_result.confidence is None or ai_result.confidence < rules["min_confidence"]:
                return False
        
        # Check maximum response time
        if "max_response_time" in rules:
            if ai_result.execution_time and ai_result.execution_time > rules["max_response_time"]:
                return False
        
        # Check for optimal solution
        if "has_optimal_solution" in rules and rules["has_optimal_solution"]:
            if "optimal_solution" not in ai_result.data:
                return False
        
        # Check for predictions
        if "has_predictions" in rules and rules["has_predictions"]:
            if "predictions" not in ai_result.data:
                return False
        
        return True
    
    def _check_expected_output(self, expected: Dict[str, Any], actual: Dict[str, Any]) -> bool:
        """Check expected output against actual"""
        for key, expected_value in expected.items():
            if key not in actual:
                return False
            
            actual_value = actual[key]
            
            # Handle different types of expected values
            if isinstance(expected_value, list):
                if actual_value not in expected_value:
                    return False
            elif isinstance(expected_value, dict):
                if "answer_contains" in expected_value:
                    answer = actual.get("answer", "")
                    for term in expected_value["answer_contains"]:
                        if term.lower() not in answer.lower():
                            return False
            else:
                if actual_value != expected_value:
                    return False
        
        return True
    
    def generate_test_report(self, results: List[TestResult]) -> Dict[str, Any]:
        """Generate test report from results"""
        total_tests = len(results)
        passed_tests = sum(1 for r in results if r.passed)
        failed_tests = total_tests - passed_tests
        
        # Calculate statistics
        execution_times = [r.execution_time for r in results]
        avg_execution_time = sum(execution_times) / len(execution_times) if execution_times else 0
        confidences = [r.confidence for r in results if r.confidence is not None]
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0
        
        # Group by solution type
        solution_stats = {}
        for result in results:
            solution_type = result.actual_output.get("solution_type", "unknown")
            if solution_type not in solution_stats:
                solution_stats[solution_type] = {"total": 0, "passed": 0}
            solution_stats[solution_type]["total"] += 1
            if result.passed:
                solution_stats[solution_type]["passed"] += 1
        
        return {
            "summary": {
                "total_tests": total_tests,
                "passed": passed_tests,
                "failed": failed_tests,
                "pass_rate": (passed_tests / total_tests * 100) if total_tests > 0 else 0,
                "avg_execution_time": avg_execution_time,
                "avg_confidence": avg_confidence
            },
            "solution_stats": solution_stats,
            "failed_tests": [
                {
                    "name": r.test_name,
                    "error": r.error_message or "Validation failed"
                }
                for r in results if not r.passed
            ],
            "detailed_results": [
                {
                    "name": r.test_name,
                    "passed": r.passed,
                    "execution_time": r.execution_time,
                    "confidence": r.confidence,
                    "error": r.error_message
                }
                for r in results
            ]
        }
    
    def save_test_report(self, report: Dict[str, Any], file_path: str):
        """Save test report to file"""
        with open(file_path, 'w') as f:
            json.dump(report, f, indent=2)
    
    def list_test_suites(self) -> List[str]:
        """List all available test suites"""
        return list(self.test_suites.keys())
    
    def get_test_suite(self, name: str) -> Optional[TestSuite]:
        """Get test suite by name"""
        return self.test_suites.get(name)

# Global test framework instance
test_framework = AITestFramework()

def get_test_framework() -> AITestFramework:
    """Get the global test framework instance"""
    return test_framework
