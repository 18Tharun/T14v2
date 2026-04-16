from __future__ import annotations

"""
Manufacturing Deviation Workflow Engine

Implements the business logic for deviation management including:
- Multi-step approval workflows
- AI analysis integration
- State management
- Role-based access control
"""

from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from enum import Enum
import json


class DeviationStatus(Enum):
    """Deviation workflow states."""
    DRAFT = "Draft"
    PENDING_TECHNICAL_REVIEW = "Pending Technical Review"
    PENDING_QUALITY_REVIEW = "Pending Quality Review"
    PENDING_PLANT_MANAGER = "Pending Plant Manager"
    PENDING_SUPPLY_CHAIN = "Pending Supply Chain Lead"
    PENDING_COMPLIANCE = "Pending Compliance Review"
    APPROVED = "Approved"
    REJECTED = "Rejected"
    CLOSED = "Closed"
    CANCELLED = "Cancelled"


class DeviationType(Enum):
    """Types of manufacturing deviations."""
    PROCESS_PARAMETER = "Process Parameter"
    MACHINE_CALIBRATION = "Machine Calibration"
    QUALITY_TOLERANCE = "Quality Tolerance"
    SUPPLIER_MATERIAL = "Supplier Material"
    MAINTENANCE_DEFERRAL = "Maintenance Deferral"
    PRODUCTION_ROUTING = "Production Re-routing"


class DeviationWorkflow:
    """Main workflow engine for manufacturing deviation management."""
    
    def __init__(self):
        self.approval_chains = self._initialize_approval_chains()
        self.risk_thresholds = self._initialize_risk_thresholds()
    
    def _initialize_approval_chains(self) -> Dict[str, List[str]]:
        """Define approval chains based on deviation type and risk."""
        return {
            "low_risk": ["Production Supervisor", "Quality Head"],
            "medium_risk": ["Production Supervisor", "Quality Head", "Plant Manager"],
            "high_risk": ["Production Supervisor", "Quality Head", "Plant Manager", "Engineering Lead"],
            "critical_risk": ["Production Supervisor", "Quality Head", "Plant Manager", "Engineering Lead", "Supply Chain Lead", "Compliance Officer"],
            "supplier_material": ["Production Supervisor", "Supply Chain Lead", "Quality Head"],
            "maintenance_deferral": ["Production Supervisor", "Engineering Lead", "Plant Manager"],
            "quality_tolerance": ["Production Supervisor", "Quality Head", "Compliance Officer"]
        }
    
    def _initialize_risk_thresholds(self) -> Dict[str, Dict[str, int]]:
        """Risk scoring thresholds for decision making."""
        return {
            "quality": {"low": 3, "medium": 6, "high": 8},
            "safety": {"low": 2, "medium": 5, "high": 8},
            "delivery": {"low": 3, "medium": 6, "high": 9},
            "compliance": {"low": 2, "medium": 5, "high": 8}
        }
    
    def create_deviation(self, deviation_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new deviation with initial workflow setup."""
        deviation = {
            "id": f"DEV-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "type": deviation_data.get("type"),
            "urgency": deviation_data.get("urgency"),
            "plant_line": deviation_data.get("plant_line"),
            "product_batch": deviation_data.get("product_batch"),
            "parameter_affected": deviation_data.get("parameter_affected"),
            "current_value": deviation_data.get("current_value"),
            "requested_value": deviation_data.get("requested_value"),
            "justification": deviation_data.get("justification"),
            "expected_duration": deviation_data.get("expected_duration"),
            "impact_areas": deviation_data.get("impact_areas", []),
            "created_date": datetime.now().isoformat(),
            "created_by": deviation_data.get("created_by"),
            "status": DeviationStatus.DRAFT.value,
            "current_approver": None,
            "approval_chain": [],
            "approval_history": [],
            "risk_score": 0,
            "ai_analysis": None,
            "compliance_mapping": None,
            "due_date": None
        }
        
        # Calculate initial due date
        duration_hours = int(deviation_data.get("expected_duration", 24))
        deviation["due_date"] = (datetime.now() + timedelta(hours=duration_hours)).isoformat()
        
        return deviation
    
    def submit_for_approval(self, deviation: Dict[str, Any]) -> Dict[str, Any]:
        """Submit deviation for approval workflow."""
        # Determine approval chain based on type and risk
        approval_chain = self._determine_approval_chain(deviation)
        deviation["approval_chain"] = approval_chain
        deviation["status"] = DeviationStatus.PENDING_TECHNICAL_REVIEW.value
        deviation["current_approver"] = approval_chain[0] if approval_chain else None
        deviation["submitted_date"] = datetime.now().isoformat()
        
        return deviation
    
    def _determine_approval_chain(self, deviation: Dict[str, Any]) -> List[str]:
        """Determine approval chain based on deviation characteristics."""
        deviation_type = deviation.get("type")
        urgency = deviation.get("urgency", "Medium")
        
        # Base chain on deviation type
        if deviation_type == DeviationType.SUPPLIER_MATERIAL.value:
            return self.approval_chains["supplier_material"]
        elif deviation_type == DeviationType.MAINTENANCE_DEFERRAL.value:
            return self.approval_chains["maintenance_deferral"]
        elif deviation_type == DeviationType.QUALITY_TOLERANCE.value:
            return self.approval_chains["quality_tolerance"]
        
        # Determine risk level for general deviations
        risk_score = deviation.get("risk_score", 5)
        if risk_score >= 8:
            return self.approval_chains["critical_risk"]
        elif risk_score >= 6:
            return self.approval_chains["high_risk"]
        elif risk_score >= 3:
            return self.approval_chains["medium_risk"]
        else:
            return self.approval_chains["low_risk"]
    
    def process_approval(self, deviation: Dict[str, Any], approver: str, 
                        decision: str, comments: str = "") -> Dict[str, Any]:
        """Process an approval decision."""
        approval_record = {
            "approver": approver,
            "decision": decision,
            "comments": comments,
            "timestamp": datetime.now().isoformat()
        }
        
        deviation["approval_history"].append(approval_record)
        
        if decision.lower() == "reject":
            deviation["status"] = DeviationStatus.REJECTED.value
            deviation["current_approver"] = None
        elif decision.lower() == "approve":
            # Move to next approver in chain
            current_index = deviation["approval_chain"].index(approver) if approver in deviation["approval_chain"] else -1
            
            if current_index >= 0 and current_index < len(deviation["approval_chain"]) - 1:
                # More approvals needed
                deviation["current_approver"] = deviation["approval_chain"][current_index + 1]
                deviation["status"] = self._get_next_status(deviation["approval_chain"][current_index + 1])
            else:
                # All approvals completed
                deviation["status"] = DeviationStatus.APPROVED.value
                deviation["current_approver"] = None
                deviation["approved_date"] = datetime.now().isoformat()
        
        return deviation
    
    def _get_next_status(self, next_approver: str) -> str:
        """Get status based on next approver role."""
        status_mapping = {
            "Production Supervisor": DeviationStatus.PENDING_TECHNICAL_REVIEW.value,
            "Quality Head": DeviationStatus.PENDING_QUALITY_REVIEW.value,
            "Plant Manager": DeviationStatus.PENDING_PLANT_MANAGER.value,
            "Engineering Lead": DeviationStatus.PENDING_TECHNICAL_REVIEW.value,
            "Supply Chain Lead": DeviationStatus.PENDING_SUPPLY_CHAIN.value,
            "Compliance Officer": DeviationStatus.PENDING_COMPLIANCE.value
        }
        return status_mapping.get(next_approver, DeviationStatus.PENDING_TECHNICAL_REVIEW.value)
    
    def calculate_risk_score(self, deviation: Dict[str, Any]) -> int:
        """Calculate comprehensive risk score for deviation."""
        risk_factors = {
            "urgency": {"Low": 1, "Medium": 3, "High": 6, "Critical": 9},
            "impact_areas": {
                "Quality": 3, "Safety": 4, "Delivery": 2, "Cost": 1, "Compliance": 4
            },
            "duration_multiplier": {
                (1, 24): 1.0,    # 1 day or less
                (25, 72): 1.2,   # 1-3 days
                (73, 168): 1.5,  # 4-7 days
                (169, 720): 2.0  # More than 1 week
            }
        }
        
        # Base risk from urgency
        base_risk = risk_factors["urgency"].get(deviation.get("urgency", "Medium"), 3)
        
        # Add impact area risks
        impact_risk = sum(
            risk_factors["impact_areas"].get(area, 1) 
            for area in deviation.get("impact_areas", [])
        )
        
        # Apply duration multiplier
        duration = int(deviation.get("expected_duration", 24))
        duration_multiplier = 1.0
        for (min_hours, max_hours), multiplier in risk_factors["duration_multiplier"].items():
            if min_hours <= duration <= max_hours:
                duration_multiplier = multiplier
                break
        
        # Calculate final risk score (capped at 10)
        risk_score = min(10, int((base_risk + impact_risk) * duration_multiplier))
        
        return risk_score
    
    def generate_ai_analysis(self, deviation: Dict[str, Any], 
                           historical_data: List[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Generate AI-powered analysis for deviation."""
        # This would integrate with the actual AI systems
        # For now, return structured analysis template
        
        risk_score = self.calculate_risk_score(deviation)
        
        analysis = {
            "risk_assessment": {
                "overall_score": risk_score,
                "quality_risk": min(10, risk_score + 1),
                "safety_risk": min(10, risk_score - 1),
                "delivery_risk": min(10, risk_score),
                "compliance_risk": min(10, risk_score + 2)
            },
            "recommendations": [
                "Implement additional quality checks during deviation period",
                "Document all parameter changes for audit trail",
                "Notify quality assurance team for increased monitoring",
                "Set up automated alerts for parameter excursions"
            ],
            "compliance_status": "Conditional" if risk_score >= 7 else "Compliant",
            "estimated_impact": f"${risk_score * 5000:,}",
            "mitigation_measures": [
                "Increased monitoring frequency",
                "Additional quality checkpoints",
                "Enhanced documentation requirements",
                "Stakeholder notification protocols"
            ],
            "historical_patterns": self._analyze_historical_patterns(deviation, historical_data or []),
            "approval_confidence": "High" if risk_score < 6 else "Medium" if risk_score < 8 else "Low"
        }
        
        return analysis
    
    def _analyze_historical_patterns(self, deviation: Dict[str, Any], 
                                    historical_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze historical patterns for similar deviations."""
        similar_deviations = [
            d for d in historical_data 
            if d.get("type") == deviation.get("type") 
            or d.get("parameter_affected") == deviation.get("parameter_affected")
        ]
        
        if not similar_deviations:
            return {"message": "No similar historical deviations found"}
        
        approved_count = len([d for d in similar_deviations if d.get("status") == "Approved"])
        rejection_rate = 1 - (approved_count / len(similar_deviations))
        
        avg_duration = sum(d.get("expected_duration", 24) for d in similar_deviations) / len(similar_deviations)
        
        return {
            "similar_deviations_count": len(similar_deviations),
            "approval_rate": approved_count / len(similar_deviations),
            "rejection_rate": rejection_rate,
            "average_duration": avg_duration,
            "common_issues": ["Documentation gaps", "Insufficient risk assessment", "Missing approvals"],
            "success_factors": ["Detailed justification", "Proper compliance mapping", "Stakeholder buy-in"]
        }
    
    def get_dashboard_metrics(self, deviations: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate dashboard metrics from deviation data."""
        total_deviations = len(deviations)
        active_deviations = len([d for d in deviations if d.get("status") not in ["Approved", "Rejected", "Closed", "Cancelled"]])
        
        pending_approvals = len([d for d in deviations if "Pending" in d.get("status", "")])
        high_risk = len([d for d in deviations if d.get("risk_score", 0) >= 7])
        
        # Status distribution
        status_counts = {}
        for deviation in deviations:
            status = deviation.get("status", "Unknown")
            status_counts[status] = status_counts.get(status, 0) + 1
        
        # Type distribution
        type_counts = {}
        for deviation in deviations:
            dev_type = deviation.get("type", "Unknown")
            type_counts[dev_type] = type_counts.get(dev_type, 0) + 1
        
        return {
            "total_deviations": total_deviations,
            "active_deviations": active_deviations,
            "pending_approvals": pending_approvals,
            "high_risk_items": high_risk,
            "approval_rate": len([d for d in deviations if d.get("status") == "Approved"]) / max(1, total_deviations),
            "status_distribution": status_counts,
            "type_distribution": type_counts,
            "average_risk_score": sum(d.get("risk_score", 0) for d in deviations) / max(1, total_deviations)
        }
