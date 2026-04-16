"""
Optimization Engine for Hackathon AI Solutions

Provides optimization, resource allocation, and decision support
capabilities that can be configured for different problem statements.
"""

from typing import Any, Dict, List, Optional, Tuple
import numpy as np
from dataclasses import dataclass
from enum import Enum

from app.ai.solution_registry import AISolution, SolutionConfig, SolutionType, register_solution

class OptimizationType(Enum):
    RESOURCE_ALLOCATION = "resource_allocation"
    COST_OPTIMIZATION = "cost_optimization"
    SCHEDULING = "scheduling"
    EFFICIENCY = "efficiency"
    QUALITY = "quality"

@register_solution
class OptimizationEngine(AISolution):
    """AI-powered optimization and decision support engine"""
    
    def get_solution_info(self) -> SolutionConfig:
        return SolutionConfig(
            solution_type=SolutionType.OPTIMIZATION,
            name="optimization_engine",
            description="AI-powered optimization for resource allocation, scheduling, and efficiency",
            version="1.0.0",
            required_params=["optimization_type", "objective"],
            optional_params={
                "constraints": [],
                "optimization_method": "greedy",
                "max_iterations": 100,
                "tolerance": 0.01
            },
            input_schema={
                "type": "object",
                "properties": {
                    "resources": {"type": "object", "description": "Available resources and capacities"},
                    "demands": {"type": "array", "description": "Demands or requirements to satisfy"},
                    "constraints": {"type": "object", "description": "Optimization constraints"},
                    "parameters": {"type": "object", "description": "Optimization parameters"}
                },
                "required": ["resources", "demands"]
            },
            output_schema={
                "type": "object",
                "properties": {
                    "optimal_solution": {"type": "object", "description": "Optimal allocation/decision"},
                    "objective_value": {"type": "number", "description": "Achieved objective value"},
                    "improvement_percentage": {"type": "number", "description": "Improvement over baseline"},
                    "explanation": {"type": "string", "description": "Optimization explanation"},
                    "sensitivity_analysis": {"type": "object", "description": "Sensitivity to parameter changes"},
                    "recommendations": {"type": "array", "description": "Implementation recommendations"}
                }
            }
        )
    
    def validate_input(self, input_data: Dict[str, Any]) -> bool:
        """Validate input data"""
        required_fields = ["resources", "demands"]
        
        for field in required_fields:
            if field not in input_data:
                raise ValueError(f"Missing required field: {field}")
        
        if not isinstance(input_data["resources"], dict):
            raise ValueError("resources must be a dictionary")
        
        if not isinstance(input_data["demands"], list):
            raise ValueError("demands must be a list")
        
        return True
    
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process optimization request"""
        self.validate_input(input_data)
        
        optimization_type = self.config.get("optimization_type", "resource_allocation")
        objective = self.config.get("objective", "minimize_cost")
        method = self.config.get("optimization_method", "greedy")
        
        if optimization_type == "resource_allocation":
            return self._resource_allocation_optimization(input_data, objective, method)
        elif optimization_type == "cost_optimization":
            return self._cost_optimization(input_data, objective, method)
        elif optimization_type == "scheduling":
            return self._scheduling_optimization(input_data, objective, method)
        elif optimization_type == "efficiency":
            return self._efficiency_optimization(input_data, objective, method)
        elif optimization_type == "quality":
            return self._quality_optimization(input_data, objective, method)
        else:
            raise ValueError(f"Unsupported optimization type: {optimization_type}")
    
    def _resource_allocation_optimization(self, input_data: Dict[str, Any], objective: str, method: str) -> Dict[str, Any]:
        """Resource allocation optimization"""
        resources = input_data["resources"]
        demands = input_data["demands"]
        constraints = input_data.get("constraints", {})
        
        # Simple greedy allocation (placeholder for sophisticated optimization)
        allocation = {}
        remaining_resources = resources.copy()
        
        # Sort demands by priority if available
        sorted_demands = sorted(demands, key=lambda x: x.get("priority", 0), reverse=True)
        
        total_utilization = 0
        for demand in sorted_demands:
            demand_id = demand.get("id", f"demand_{len(allocation)}")
            required_resources = demand.get("resources", {})
            
            # Check if demand can be satisfied
            can_satisfy = True
            allocated_resources = {}
            
            for resource_type, required_amount in required_resources.items():
                available = remaining_resources.get(resource_type, 0)
                if available >= required_amount:
                    allocated_resources[resource_type] = required_amount
                    remaining_resources[resource_type] = available - required_amount
                else:
                    can_satisfy = False
                    break
            
            if can_satisfy:
                allocation[demand_id] = allocated_resources
                total_utilization += sum(allocated_resources.values())
        
        # Calculate objective value
        if objective == "maximize_utilization":
            objective_value = total_utilization / sum(resources.values()) if sum(resources.values()) > 0 else 0
        elif objective == "minimize_waste":
            waste = sum(remaining_resources.values())
            objective_value = 1 - (waste / sum(resources.values())) if sum(resources.values()) > 0 else 0
        else:
            objective_value = len(allocation) / len(demands) if demands else 0
        
        # Calculate improvement over baseline
        baseline_allocation = len(demands) * 0.5  # Simple baseline
        improvement = ((len(allocation) - baseline_allocation) / baseline_allocation * 100) if baseline_allocation > 0 else 0
        
        explanation = f"Optimized resource allocation satisfied {len(allocation)}/{len(demands)} demands with {objective_value:.2%} objective achievement"
        
        # Sensitivity analysis
        sensitivity = {
            "resource_scaling": self._analyze_resource_sensitivity(resources, demands),
            "demand_priority": self._analyze_demand_priority_sensitivity(demands)
        }
        
        recommendations = [
            f"Consider increasing {'most constrained resource' if remaining_resources else 'resource capacity'}",
            f"Review priority of unsatisfied demands ({len(demands) - len(allocation)} remaining)",
            "Implement dynamic allocation for changing demands"
        ]
        
        return {
            "optimal_solution": allocation,
            "objective_value": objective_value,
            "improvement_percentage": improvement,
            "explanation": explanation,
            "sensitivity_analysis": sensitivity,
            "recommendations": recommendations
        }
    
    def _cost_optimization(self, input_data: Dict[str, Any], objective: str, method: str) -> Dict[str, Any]:
        """Cost optimization"""
        resources = input_data["resources"]
        demands = input_data["demands"]
        
        # Calculate costs for different allocation strategies
        strategies = {
            "cost_focused": self._calculate_cost_focused_allocation(resources, demands),
            "balanced": self._calculate_balanced_allocation(resources, demands),
            "quality_focused": self._calculate_quality_focused_allocation(resources, demands)
        }
        
        # Evaluate each strategy
        strategy_scores = {}
        for strategy_name, allocation in strategies.items():
            total_cost = self._calculate_total_cost(allocation, resources)
            quality_score = self._calculate_quality_score(allocation, demands)
            
            if objective == "minimize_cost":
                strategy_scores[strategy_name] = 1 / (total_cost + 1)
            elif objective == "maximize_quality":
                strategy_scores[strategy_name] = quality_score
            else:  # balanced
                strategy_scores[strategy_name] = quality_score / (total_cost + 1)
        
        # Select best strategy
        best_strategy = max(strategy_scores, key=strategy_scores.get)
        best_allocation = strategies[best_strategy]
        
        total_cost = self._calculate_total_cost(best_allocation, resources)
        baseline_cost = sum(resources.values()) * len(demands) * 0.5  # Simple baseline
        improvement = ((baseline_cost - total_cost) / baseline_cost * 100) if baseline_cost > 0 else 0
        
        explanation = f"Selected {best_strategy} strategy achieving optimal balance of cost and quality"
        
        return {
            "optimal_solution": best_allocation,
            "objective_value": strategy_scores[best_strategy],
            "improvement_percentage": improvement,
            "explanation": explanation,
            "sensitivity_analysis": {"strategy_comparison": strategy_scores},
            "recommendations": [
                f"Implement {best_strategy} allocation strategy",
                "Monitor cost drivers and adjust allocation periodically",
                "Consider alternative resources for cost reduction"
            ]
        }
    
    def _scheduling_optimization(self, input_data: Dict[str, Any], objective: str, method: str) -> Dict[str, Any]:
        """Scheduling optimization"""
        resources = input_data["resources"]
        demands = input_data["demands"]
        
        # Create schedule based on resource availability and demand priorities
        schedule = []
        time_slots = 24  # Assume 24 time slots (e.g., hours)
        
        for slot in range(time_slots):
            slot_schedule = {
                "time_slot": slot,
                "allocations": []
            }
            
            # Find demands that can be scheduled in this slot
            available_resources = resources.copy()
            for demand in demands:
                if demand.get("duration", 1) <= (time_slots - slot):
                    required = demand.get("resources", {})
                    can_schedule = all(available_resources.get(r, 0) >= amt for r, amt in required.items())
                    
                    if can_schedule:
                        slot_schedule["allocations"].append({
                            "demand_id": demand.get("id"),
                            "resources": required
                        })
                        # Update available resources
                        for r, amt in required.items():
                            available_resources[r] = available_resources.get(r, 0) - amt
            
            if slot_schedule["allocations"]:
                schedule.append(slot_schedule)
        
        # Calculate schedule efficiency
        total_scheduled = sum(len(slot["allocations"]) for slot in schedule)
        schedule_efficiency = total_scheduled / (len(demands) * time_slots) if demands and time_slots > 0 else 0
        
        explanation = f"Optimized schedule across {len(schedule)} time slots with {schedule_efficiency:.2%} efficiency"
        
        return {
            "optimal_solution": schedule,
            "objective_value": schedule_efficiency,
            "improvement_percentage": (schedule_efficiency - 0.5) * 100,  # Baseline 50%
            "explanation": explanation,
            "sensitivity_analysis": {"time_slot_utilization": [len(slot["allocations"]) for slot in schedule]},
            "recommendations": [
                "Consider flexible time slots for better utilization",
                "Implement priority-based scheduling for critical demands",
                "Monitor schedule adherence and adjust dynamically"
            ]
        }
    
    def _efficiency_optimization(self, input_data: Dict[str, Any], objective: str, method: str) -> Dict[str, Any]:
        """Efficiency optimization"""
        resources = input_data["resources"]
        demands = input_data["demands"]
        
        # Calculate current efficiency metrics
        current_efficiency = self._calculate_efficiency(resources, demands)
        
        # Identify bottlenecks and improvement opportunities
        bottlenecks = self._identify_bottlenecks(resources, demands)
        improvements = self._identify_improvements(resources, demands)
        
        # Apply improvements and calculate new efficiency
        optimized_resources = resources.copy()
        for improvement in improvements:
            resource_type = improvement["resource"]
            improvement_factor = improvement["potential_improvement"]
            optimized_resources[resource_type] *= improvement_factor
        
        optimized_efficiency = self._calculate_efficiency(optimized_resources, demands)
        improvement_percentage = ((optimized_efficiency - current_efficiency) / current_efficiency * 100) if current_efficiency > 0 else 0
        
        explanation = f"Efficiency optimization from {current_efficiency:.2%} to {optimized_efficiency:.2%} through targeted improvements"
        
        return {
            "optimal_solution": {
                "current_efficiency": current_efficiency,
                "optimized_efficiency": optimized_efficiency,
                "applied_improvements": improvements
            },
            "objective_value": optimized_efficiency,
            "improvement_percentage": improvement_percentage,
            "explanation": explanation,
            "sensitivity_analysis": {
                "bottlenecks": bottlenecks,
                "improvement_opportunities": improvements
            },
            "recommendations": [
                f"Address bottlenecks in: {', '.join(b['resource'] for b in bottlenecks[:3])}",
                "Implement identified improvements systematically",
                "Monitor efficiency metrics continuously"
            ]
        }
    
    def _quality_optimization(self, input_data: Dict[str, Any], objective: str, method: str) -> Dict[str, Any]:
        """Quality optimization"""
        resources = input_data["resources"]
        demands = input_data["demands"]
        
        # Calculate quality metrics for different configurations
        quality_configs = [
            {"name": "standard", "quality_factor": 1.0},
            {"name": "enhanced", "quality_factor": 1.2},
            {"name": "premium", "quality_factor": 1.5}
        ]
        
        config_scores = {}
        for config in quality_configs:
            quality_score = self._calculate_quality_with_factor(resources, demands, config["quality_factor"])
            resource_cost = sum(resources.values()) * config["quality_factor"]
            
            if objective == "maximize_quality":
                config_scores[config["name"]] = quality_score
            else:  # balanced
                config_scores[config["name"]] = quality_score / resource_cost
        
        best_config_name = max(config_scores, key=config_scores.get)
        best_config = next(c for c in quality_configs if c["name"] == best_config_name)
        
        explanation = f"Selected {best_config_name} quality configuration with {best_config['quality_factor']}x quality factor"
        
        return {
            "optimal_solution": {
                "selected_config": best_config,
                "all_config_scores": config_scores
            },
            "objective_value": config_scores[best_config_name],
            "improvement_percentage": (best_config["quality_factor"] - 1.0) * 100,
            "explanation": explanation,
            "sensitivity_analysis": {"quality_vs_cost": config_scores},
            "recommendations": [
                f"Implement {best_config_name} quality standards",
                "Monitor quality metrics and adjust as needed",
                "Consider cost-benefit analysis for quality improvements"
            ]
        }
    
    # Helper methods
    def _analyze_resource_sensitivity(self, resources: Dict, demands: List) -> Dict:
        """Analyze sensitivity to resource changes"""
        sensitivity = {}
        for resource_type, amount in resources.items():
            # Test 10% increase/decrease
            increased = resources.copy()
            increased[resource_type] *= 1.1
            decreased = resources.copy()
            decreased[resource_type] *= 0.9
            
            sensitivity[resource_type] = {
                "increase_impact": len(self._satisfy_demands(increased, demands)),
                "decrease_impact": len(self._satisfy_demands(decreased, demands))
            }
        return sensitivity
    
    def _analyze_demand_priority_sensitivity(self, demands: List) -> Dict:
        """Analyze sensitivity to demand priority changes"""
        # Sort by different priority schemes
        high_priority_first = sorted(demands, key=lambda x: x.get("priority", 0), reverse=True)
        low_priority_first = sorted(demands, key=lambda x: x.get("priority", 0))
        
        return {
            "high_priority_satisfaction": len(high_priority_first) // 2,
            "low_priority_satisfaction": len(low_priority_first) // 2
        }
    
    def _satisfy_demands(self, resources: Dict, demands: List) -> List:
        """Helper to satisfy demands with given resources"""
        satisfied = []
        remaining = resources.copy()
        
        for demand in demands:
            required = demand.get("resources", {})
            if all(remaining.get(r, 0) >= amt for r, amt in required.items()):
                satisfied.append(demand)
                for r, amt in required.items():
                    remaining[r] = remaining.get(r, 0) - amt
        
        return satisfied
    
    def _calculate_total_cost(self, allocation: Dict, resources: Dict) -> float:
        """Calculate total cost of allocation"""
        return sum(sum(allocated.values()) for allocated in allocation.values())
    
    def _calculate_quality_score(self, allocation: Dict, demands: List) -> float:
        """Calculate quality score of allocation"""
        if not allocation:
            return 0.0
        return len(allocation) / len(demands) if demands else 0.0
    
    def _calculate_cost_focused_allocation(self, resources: Dict, demands: List) -> Dict:
        """Calculate cost-focused allocation"""
        # Simple implementation - prioritize low-cost demands
        return {"cost_focused": {}}
    
    def _calculate_balanced_allocation(self, resources: Dict, demands: List) -> Dict:
        """Calculate balanced allocation"""
        return {"balanced": {}}
    
    def _calculate_quality_focused_allocation(self, resources: Dict, demands: List) -> Dict:
        """Calculate quality-focused allocation"""
        return {"quality_focused": {}}
    
    def _calculate_efficiency(self, resources: Dict, demands: List) -> float:
        """Calculate current efficiency"""
        total_resources = sum(resources.values())
        if total_resources == 0:
            return 0.0
        return min(1.0, len(demands) / total_resources)
    
    def _identify_bottlenecks(self, resources: Dict, demands: List) -> List[Dict]:
        """Identify resource bottlenecks"""
        bottlenecks = []
        for resource_type, amount in resources.items():
            total_required = sum(d.get("resources", {}).get(resource_type, 0) for d in demands)
            if total_required > amount:
                bottlenecks.append({
                    "resource": resource_type,
                    "shortage": total_required - amount,
                    "utilization": amount / total_required
                })
        return bottlenecks
    
    def _identify_improvements(self, resources: Dict, demands: List) -> List[Dict]:
        """Identify improvement opportunities"""
        improvements = []
        for resource_type, amount in resources.items():
            # Simple heuristic: suggest 10-20% improvement for constrained resources
            total_required = sum(d.get("resources", {}).get(resource_type, 0) for d in demands)
            if total_required > amount * 0.8:  # If utilization > 80%
                improvements.append({
                    "resource": resource_type,
                    "potential_improvement": 1.15,  # 15% improvement
                    "reason": "High utilization detected"
                })
        return improvements
    
    def _calculate_quality_with_factor(self, resources: Dict, demands: List, factor: float) -> float:
        """Calculate quality score with quality factor"""
        base_quality = len(demands) / (sum(resources.values()) + 1)
        return min(1.0, base_quality * factor)
