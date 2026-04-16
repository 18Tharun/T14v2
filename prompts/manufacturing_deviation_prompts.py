"""
Manufacturing Deviation Domain-Specific Prompts

This module contains structured prompts for AI systems in the manufacturing deviation management workflow.
Each prompt is designed for specific AI infusion points in the business process.
"""

from typing import Dict, List
from langchain_core.prompts import ChatPromptTemplate


class ManufacturingDeviationPrompts:
    """Collection of domain-specific prompts for manufacturing deviation management."""
    
    @staticmethod
    def deviation_justification_prompt() -> ChatPromptTemplate:
        """Generate comprehensive deviation justifications with compliance mapping."""
        template = """
        You are an expert manufacturing compliance officer with deep knowledge of FSSAI regulations, 
        ISO standards, and manufacturing best practices.
        
        TASK: Generate a comprehensive deviation justification based on the provided information.
        
        DEVIATION DETAILS:
        - Type: {deviation_type}
        - Plant/Line: {plant_line}
        - Product/Batch: {product_batch}
        - Parameter Affected: {parameter_affected}
        - Current Value: {current_value}
        - Requested Value: {requested_value}
        - Duration: {duration} hours
        - Business Justification: {justification}
        
        COMPLIANCE CONTEXT:
        {compliance_context}
        
        HISTORICAL PATTERNS:
        {historical_patterns}
        
        Generate a structured justification including:
        
        1. EXECUTIVE SUMMARY (2-3 sentences)
        2. TECHNICAL RATIONALE (detailed explanation)
        3. COMPLIANCE ANALYSIS (relevant regulations and standards)
        4. RISK ASSESSMENT (quality, safety, delivery impact)
        5. MITIGATION MEASURES (controls and monitoring)
        6. APPROVAL RECOMMENDATION (with confidence level)
        
        Format the response in clear sections with bullet points where appropriate.
        Include specific regulation references and compliance codes.
        """
        return ChatPromptTemplate.from_template(template)
    
    @staticmethod
    def risk_assessment_prompt() -> ChatPromptTemplate:
        """AI-powered risk assessment for manufacturing deviations."""
        template = """
        You are a manufacturing risk assessment specialist with expertise in:
        - Food safety and quality management
        - Operational risk evaluation
        - Regulatory compliance risk
        - Supply chain impact analysis
        
        TASK: Assess risk levels for the manufacturing deviation described below.
        
        DEVIATION INFORMATION:
        - Type: {deviation_type}
        - Urgency: {urgency}
        - Impact Areas: {impact_areas}
        - Plant/Line: {plant_line}
        - Product: {product_batch}
        - Parameter: {parameter_affected}
        - Duration: {duration} hours
        - Current/Requested Values: {current_value} / {requested_value}
        
        HISTORICAL SIMILAR DEVIATIONS:
        {historical_data}
        
        COMPLIANCE REFERENCES:
        {compliance_refs}
        
        Provide a comprehensive risk assessment with:
        
        1. RISK SCORES (1-10 scale for each dimension):
           - Quality Risk
           - Safety Risk  
           - Delivery Risk
           - Compliance Risk
           - Overall Risk Score
        
        2. RISK RATIONALE:
           - Explain each risk score
           - Identify critical failure points
           - Consider cumulative effects
        
        3. RISK MITIGATION RECOMMENDATIONS:
           - Immediate actions required
           - Monitoring procedures
           - Contingency plans
        
        4. DECISION SUPPORT:
           - Approve/Reject/Modify recommendation
           - Required approval level
           - Conditions for approval
        
        Format as structured assessment with clear scoring and actionable recommendations.
        """
        return ChatPromptTemplate.from_template(template)
    
    @staticmethod
    def compliance_mapping_prompt() -> ChatPromptTemplate:
        """Map deviations to relevant compliance requirements and regulations."""
        template = """
        You are a compliance mapping expert specializing in manufacturing regulations.
        
        TASK: Map the manufacturing deviation to relevant compliance requirements.
        
        DEVIATION DETAILS:
        - Type: {deviation_type}
        - Parameter: {parameter_affected}
        - Industry: {industry_sector}
        - Product Category: {product_category}
        
        AVAILABLE REGULATIONS AND STANDARDS:
        {regulation_database}
        
        Provide comprehensive compliance mapping including:
        
        1. DIRECT APPLICABLE REGULATIONS:
           - FSSAI sections/clauses
           - ISO standards requirements
           - Industry-specific standards
           - Government regulations
        
        2. COMPLIANCE REQUIREMENTS:
           - Mandatory conditions
           - Recommended best practices
           - Documentation requirements
           - Approval procedures
        
        3. DEVIATION IMPACT ANALYSIS:
           - Compliance level (Full/Partial/Non-compliant)
           - Risk of non-compliance
           - Remediation requirements
        
        4. APPROVAL PATHWAY:
           - Required approvals
           - Documentation needed
           - Timeline requirements
           - Reporting obligations
        
        Use specific regulation codes and section references. Include citation numbers for traceability.
        """
        return ChatPromptTemplate.from_template(template)
    
    @staticmethod
    def approval_recommendation_prompt() -> ChatPromptTemplate:
        """Generate AI-powered recommendations for approval decisions."""
        template = """
        You are an experienced manufacturing operations manager with expertise in deviation management.
        
        TASK: Provide approval recommendation for the manufacturing deviation.
        
        DEVIATION SUMMARY:
        {deviation_summary}
        
        AI ANALYSIS RESULTS:
        - Risk Assessment: {risk_assessment}
        - Compliance Mapping: {compliance_mapping}
        - Historical Impact: {historical_impact}
        
        BUSINESS CONTEXT:
        - Production Schedule Impact: {schedule_impact}
        - Customer Commitments: {customer_commitments}
        - Resource Availability: {resource_availability}
        
        Provide approval recommendation with:
        
        1. RECOMMENDATION (Approve/Reject/Modify):
           - Clear decision with confidence level (High/Medium/Low)
           - Primary decision factors
           - Risk tolerance consideration
        
        2. CONDITIONS FOR APPROVAL (if applicable):
           - Required monitoring
           - Additional documentation
           - Time limitations
           - Quality checkpoints
        
        3. ALTERNATIVE OPTIONS (if rejection recommended):
           - Alternative approaches
           - Process modifications
           - Schedule adjustments
        
        4. IMPLEMENTATION GUIDANCE:
           - Next steps
           - Responsible parties
           - Timeline requirements
           - Success criteria
        
        Format as actionable recommendation for approver decision-making.
        """
        return ChatPromptTemplate.from_template(template)
    
    @staticmethod
    def impact_analysis_prompt() -> ChatPromptTemplate:
        """Analyze comprehensive impact of manufacturing deviations."""
        template = """
        You are a manufacturing impact analyst specializing in operational and business impact assessment.
        
        TASK: Analyze comprehensive impact of the manufacturing deviation.
        
        DEVIATION DETAILS:
        {deviation_details}
        
        PRODUCTION CONTEXT:
        - Current Production Schedule: {production_schedule}
        - Customer Orders: {customer_orders}
        - Inventory Levels: {inventory_levels}
        - Resource Constraints: {resource_constraints}
        
        Analyze impact across dimensions:
        
        1. PRODUCTION IMPACT:
           - Output quantity effects
           - Quality implications
           - Resource utilization changes
           - Timeline adjustments
        
        2. FINANCIAL IMPACT:
           - Direct cost implications
           - Revenue impact
           - Penalties or bonuses
           - Resource cost changes
        
        3. CUSTOMER IMPACT:
           - Delivery schedule effects
           - Quality perception
           - Contract compliance
           - Relationship implications
        
        4. SUPPLY CHAIN IMPACT:
           - Supplier coordination needs
           - Logistics adjustments
           - Inventory management
           - Downstream effects
        
        5. COMPLIANCE IMPACT:
           - Regulatory reporting requirements
           - Audit implications
           - Certification maintenance
           - Documentation needs
        
        Provide quantitative estimates where possible and qualitative assessment for complex factors.
        Include confidence levels for each impact assessment.
        """
        return ChatPromptTemplate.from_template(template)
    
    @staticmethod
    def audit_trail_prompt() -> ChatPromptTemplate:
        """Generate comprehensive audit trail documentation."""
        template = """
        You are a compliance auditor responsible for maintaining complete audit trails.
        
        TASK: Generate comprehensive audit trail documentation for the deviation.
        
        DEVIATION LIFECYCLE:
        {deviation_lifecycle}
        
        DECISION RECORDS:
        {decision_records}
        
        COMMUNICATION LOGS:
        {communication_logs}
        
        Generate audit trail including:
        
        1. DEVIATION TIMELINE:
           - Creation timestamp and initiator
           - All status changes with timestamps
           - Approval/rejection decisions
           - Closure and resolution
        
        2. DECISION MAKER RECORDS:
           - Name and role of each approver
           - Decision rationale
           - Supporting documentation reviewed
           - Conditions imposed
        
        3. COMMUNICATION RECORDS:
           - Notifications sent
           - Stakeholder consultations
           - External communications
           - Documentation updates
        
        4. COMPLIANCE VERIFICATION:
           - Regulation compliance checks
           - Standard adherence verification
           - Risk mitigation confirmation
           - Quality assurance validation
        
        5. LESSONS LEARNED:
           - Root cause analysis
           - Process improvement opportunities
           - Prevention strategies
           - Knowledge capture
        
        Format as comprehensive audit documentation suitable for regulatory review.
        """
        return ChatPromptTemplate.from_template(template)


def get_all_manufacturing_prompts() -> Dict[str, ChatPromptTemplate]:
    """Get all manufacturing deviation prompts."""
    return {
        "justification": ManufacturingDeviationPrompts.deviation_justification_prompt(),
        "risk_assessment": ManufacturingDeviationPrompts.risk_assessment_prompt(),
        "compliance_mapping": ManufacturingDeviationPrompts.compliance_mapping_prompt(),
        "approval_recommendation": ManufacturingDeviationPrompts.approval_recommendation_prompt(),
        "impact_analysis": ManufacturingDeviationPrompts.impact_analysis_prompt(),
        "audit_trail": ManufacturingDeviationPrompts.audit_trail_prompt()
    }
