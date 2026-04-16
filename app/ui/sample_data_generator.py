from __future__ import annotations

"""
Sample Data Generator for Manufacturing Deviation MVP

Generates realistic sample data for demo purposes including:
- Deviation records
- SOP documents
- FSSAI regulation excerpts
- User profiles and roles
- Historical data for AI training
"""

import json
from datetime import datetime, timedelta
from typing import List, Dict, Any
import random


class SampleDataGenerator:
    """Generate sample manufacturing deviation data for MVP demo."""
    
    def __init__(self):
        self.deviation_types = [
            "Process Parameter", "Machine Calibration", "Quality Tolerance",
            "Supplier Material", "Maintenance Deferral", "Production Re-routing"
        ]
        
        self.plant_lines = [
            "Plant A - Line 1", "Plant A - Line 2", "Plant B - Line 1",
            "Plant B - Line 2", "Plant C - Line 1"
        ]
        
        self.products = [
            "PROD-001", "PROD-002", "PROD-003", "PROD-004", "PROD-005"
        ]
        
        self.parameters = [
            "Temperature", "Pressure", "Flow Rate", "pH Level", "Moisture Content",
            "Viscosity", "Particle Size", "Concentration", "Speed", "Timing"
        ]
        
        self.users = [
            {"name": "John Smith", "role": "Plant Manager"},
            {"name": "Sarah Johnson", "role": "Quality Head"},
            {"name": "Mike Wilson", "role": "Production Supervisor"},
            {"name": "Lisa Chen", "role": "Engineering Lead"},
            {"name": "David Kumar", "role": "Supply Chain Lead"},
            {"name": "Anna Rodriguez", "role": "Compliance Officer"}
        ]
    
    def generate_deviation_sample(self, count: int = 10) -> List[Dict[str, Any]]:
        """Generate sample deviation records."""
        deviations = []
        
        for i in range(count):
            created_date = datetime.now() - timedelta(days=random.randint(0, 30))
            due_date = created_date + timedelta(days=random.randint(1, 14))
            
            deviation = {
                "id": f"DEV-{i+1:03d}",
                "type": random.choice(self.deviation_types),
                "urgency": random.choice(["Low", "Medium", "High", "Critical"]),
                "impact_areas": random.sample(["Quality", "Safety", "Delivery", "Cost", "Compliance"], k=random.randint(1, 3)),
                "plant_line": random.choice(self.plant_lines),
                "product_batch": f"{random.choice(self.products)}-{random.randint(1000, 9999)}",
                "parameter_affected": random.choice(self.parameters),
                "expected_duration": random.randint(1, 168),  # 1 hour to 1 week
                "current_value": f"{random.uniform(20.0, 100.0):.2f}",
                "requested_value": f"{random.uniform(20.0, 100.0):.2f}",
                "justification": self._generate_justification(),
                "description": self._generate_description(),
                "status": random.choice(["Draft", "Pending Approval", "Approved", "Rejected", "Closed"]),
                "created_date": created_date.isoformat(),
                "due_date": due_date.isoformat(),
                "created_by": random.choice(self.users)["name"],
                "risk_score": random.randint(1, 10),
                "ai_analysis": self._generate_ai_analysis(),
                "compliance_references": self._generate_compliance_refs()
            }
            
            # Add approval history if approved/rejected
            if deviation["status"] in ["Approved", "Rejected"]:
                deviation["approved_by"] = random.choice(self.users)["name"]
                deviation["approved_date"] = (created_date + timedelta(hours=random.randint(1, 72))).isoformat()
            
            deviations.append(deviation)
        
        return deviations
    
    def _generate_justification(self) -> str:
        """Generate realistic justification text."""
        justifications = [
            "Equipment malfunction requires temporary parameter adjustment to maintain production schedule",
            "Raw material quality variation necessitates processing parameter modification",
            "Urgent customer order requires accelerated processing with controlled risk",
            "Preventive maintenance scheduling requires temporary production re-routing",
            "Supplier delivery delay requires alternative material usage with proper documentation",
            "Quality improvement initiative requires experimental parameter testing"
        ]
        return random.choice(justifications)
    
    def _generate_description(self) -> str:
        """Generate deviation description."""
        descriptions = [
            "Temperature deviation in pasteurization process due to equipment sensor calibration",
            "Moisture content tolerance relaxation for incoming raw material batch",
            "Production line speed adjustment to meet urgent delivery requirements",
            "pH level modification for product formulation optimization",
            "Pressure reduction in drying process to accommodate equipment limitations",
            "Flow rate adjustment to compensate for viscosity changes in raw material"
        ]
        return random.choice(descriptions)
    
    def _generate_ai_analysis(self) -> Dict[str, Any]:
        """Generate AI analysis results."""
        return {
            "risk_assessment": {
                "quality_risk": random.randint(1, 5),
                "safety_risk": random.randint(1, 5),
                "delivery_risk": random.randint(1, 5),
                "compliance_risk": random.randint(1, 5)
            },
            "recommendations": [
                "Implement additional quality checks during deviation period",
                "Document all parameter changes for audit trail",
                "Notify quality assurance team for increased monitoring"
            ],
            "compliance_status": random.choice(["Compliant", "Conditional", "Requires Review"]),
            "estimated_impact": f"${random.randint(1000, 50000):,}"
        }
    
    def _generate_compliance_refs(self) -> List[str]:
        """Generate compliance reference codes."""
        refs = [
            "FSSAI-2.1.1", "FSSAI-2.3.4", "ISO-9001-8.2.3", "ISO-22000-7.2.1",
            "SOP-QUAL-001", "SOP-PROD-005", "GMP-Section-4.2", "HACCP-CCP-2"
        ]
        return random.sample(refs, k=random.randint(1, 3))
    
    def generate_sop_documents(self) -> List[Dict[str, Any]]:
        """Generate sample SOP documents for RAG ingestion."""
        sops = [
            {
                "title": "SOP-QA-001: Temperature Control in Food Processing",
                "content": """
                Standard Operating Procedure: Temperature Control
                
                1. Purpose
                This procedure outlines the requirements for temperature control during food processing operations.
                
                2. Scope
                Applies to all food processing lines where temperature is a critical control point.
                
                3. Responsibilities
                - Production Supervisor: Monitor temperature parameters
                - Quality Assurance: Verify temperature records
                - Maintenance: Calibrate temperature sensors
                
                4. Procedure
                4.1 Pre-Operation Checks
                - Verify temperature sensors are calibrated within ±0.5°C
                - Check recording systems are operational
                
                4.2 Operational Parameters
                - Pasteurization: 72°C for 15 seconds (HTST)
                - Cooking: Minimum 74°C for 30 seconds
                - Cooling: From 60°C to 21°C within 2 hours
                
                4.3 Deviation Protocol
                - Any deviation >2°C requires immediate notification
                - Document deviation in deviation log
                - Obtain quality approval before proceeding
                
                5. Documentation
                - Temperature logs maintained for 2 years
                - Deviation records retained for 3 years
                
                6. References
                - FSSAI Regulation 2.1.1
                - HACCP Principle 3
                """,
                "doc_type": "sop",
                "year": "2023",
                "category": "Quality Assurance"
            },
            {
                "title": "SOP-PROD-002: Machine Calibration Requirements",
                "content": """
                Standard Operating Procedure: Machine Calibration
                
                1. Purpose
                Establish requirements for regular machine calibration to ensure product consistency.
                
                2. Scope
                Applies to all production equipment with critical parameter controls.
                
                3. Calibration Schedule
                3.1 Daily Calibration
                - Check zero points and span settings
                - Verify sensor accuracy against standards
                
                3.2 Weekly Calibration
                - Full calibration verification
                - Documentation of calibration results
                
                3.3 Monthly Calibration
                - Professional calibration service
                - Certificate of calibration
                
                4. Deviation Management
                - Calibration deviation >1% requires immediate action
                - Equipment quarantine until re-calibrated
                - Quality approval required for continued use
                
                5. Records
                - Calibration logs maintained for 5 years
                - Deviation reports for audit purposes
                
                6. References
                - ISO-9001-7.1.6
                - GMP Section 5.1
                """,
                "doc_type": "sop",
                "year": "2023",
                "category": "Production"
            },
            {
                "title": "FSSAI Regulation 2.1.1: Temperature Requirements",
                "content": """
                Food Safety and Standards (Food Products Standards and Food Additives) Regulations, 2011
                
                Regulation 2.1.1: Temperature Control Requirements
                
                2.1.1.1 General Requirements
                All food processing establishments shall maintain adequate temperature control
                to ensure food safety and prevent foodborne illness.
                
                2.1.1.2 Specific Temperature Requirements
                
                a) Milk and Milk Products
                - Pasteurization: Not less than 72°C for 15 seconds
                - Storage: 4°C or below for refrigerated products
                - Frozen: -18°C or below for frozen products
                
                b) Meat and Meat Products
                - Cooking: Minimum internal temperature of 74°C
                - Hot holding: 60°C or above
                - Cooling: From 60°C to 21°C within 2 hours
                
                c) Ready-to-Eat Foods
                - Hot holding: 60°C or above
                - Cold holding: 5°C or below
                
                2.1.1.3 Deviation Requirements
                Any deviation from specified temperature requirements shall:
                a) Be immediately documented
                b) Be assessed for food safety impact
                c) Require approval from designated food safety officer
                d) Include corrective action plan
                
                2.1.1.4 Documentation Requirements
                - Temperature monitoring records maintained for 2 years
                - Deviation records with corrective actions maintained for 3 years
                - Calibration certificates for temperature measuring devices
                
                2.1.1.5 Enforcement
                Non-compliance with temperature requirements may result in:
                - Product recall procedures
                - Facility suspension
                - Legal action as per Food Safety and Standards Act
                """,
                "doc_type": "regulation",
                "year": "2011",
                "category": "FSSAI"
            }
        ]
        
        return sops
    
    def generate_user_profiles(self) -> List[Dict[str, Any]]:
        """Generate user profile data."""
        return self.users
    
    def save_sample_data(self, output_dir: str = "sample_data"):
        """Save all sample data to files."""
        import os
        
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # Save deviations
        deviations = self.generate_deviation_sample(15)
        with open(f"{output_dir}/deviations.json", "w") as f:
            json.dump(deviations, f, indent=2, default=str)
        
        # Save SOPs
        sops = self.generate_sop_documents()
        with open(f"{output_dir}/sops.json", "w") as f:
            json.dump(sops, f, indent=2)
        
        # Save user profiles
        users = self.generate_user_profiles()
        with open(f"{output_dir}/users.json", "w") as f:
            json.dump(users, f, indent=2)
        
        print(f"Sample data saved to {output_dir}/")
        return deviations, sops, users


if __name__ == "__main__":
    generator = SampleDataGenerator()
    deviations, sops, users = generator.save_sample_data()
    print(f"Generated {len(deviations)} deviations, {len(sops)} SOPs, {len(users)} user profiles")
