from __future__ import annotations

"""
Manufacturing Deviation Management Dashboard

User-friendly interface focused on business processes rather than technical RAG configuration.
This replaces the generic RAG interface with manufacturing-specific workflows.
"""

import sys
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import json

# Add project root to Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
from dotenv import load_dotenv
import pandas as pd

from app.ai.llm_factory import build_chat_llm, build_embeddings
from app.core.settings import get_settings
from app.rag.rag_graph import build_rag_graph, prompts_from_file
from app.ui.deviation_workflow import DeviationWorkflow
from app.ui.sample_data_generator import SampleDataGenerator


def ensure_session():
    """Initialize Streamlit session state for manufacturing workflow."""
    session_keys = [
        "current_user", "user_role", "deviations", "approval_queue", 
        "ai_analyses", "selected_deviation", "workflow_state"
    ]
    
    for key in session_keys:
        if key not in st.session_state:
            if key == "current_user":
                st.session_state[key] = "Demo User"
            elif key == "user_role":
                st.session_state[key] = "Plant Manager"
            elif key in ["deviations", "approval_queue", "ai_analyses"]:
                st.session_state[key] = []
            elif key == "selected_deviation":
                st.session_state[key] = None
            elif key == "workflow_state":
                st.session_state[key] = "dashboard"


def render_user_profile():
    """Render user profile and role information."""
    with st.sidebar:
        st.subheader("User Profile")
        st.write(f"**Name:** {st.session_state.current_user}")
        st.write(f"**Role:** {st.session_state.user_role}")
        
        # Role-based access indicator
        role_permissions = {
            "Plant Manager": ["Create", "Approve", "View Analytics"],
            "Quality Head": ["Approve", "Review", "Compliance Check"],
            "Production Supervisor": ["Create", "Track", "Report"],
            "Engineering Lead": ["Technical Review", "Approve"],
            "Supply Chain Lead": ["Material Review", "Approve"],
            "Compliance Officer": ["Audit", "Compliance Review"]
        }
        
        permissions = role_permissions.get(st.session_state.user_role, ["View"])
        st.write("**Permissions:**")
        for perm in permissions:
            st.write(f"- {perm}")
        
        st.divider()


def render_dashboard():
    """Main dashboard with deviation overview and metrics."""
    st.header("Manufacturing Deviation Dashboard")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Active Deviations", len(st.session_state.deviations))
    
    with col2:
        pending_approvals = len([d for d in st.session_state.deviations if d["status"] == "Pending Approval"])
        st.metric("Pending Approvals", pending_approvals)
    
    with col3:
        high_risk = len([d for d in st.session_state.deviations if d.get("risk_score", 0) >= 7])
        st.metric("High Risk Items", high_risk)
    
    with col4:
        today = datetime.now().date()
        due_today = len([d for d in st.session_state.deviations 
                        if d.get("due_date") == today.isoformat()])
        st.metric("Due Today", due_today)
    
    st.divider()
    
    # Recent deviations table
    st.subheader("Recent Deviations")
    if st.session_state.deviations:
        df = pd.DataFrame(st.session_state.deviations)
        display_columns = ["id", "type", "description", "status", "risk_score", "created_date"]
        available_columns = [col for col in display_columns if col in df.columns]
        st.dataframe(df[available_columns], width='stretch')
    else:
        st.info("No deviations recorded. Create your first deviation to get started.")


def render_deviation_creation():
    """Deviation creation form with AI assistance."""
    st.header("Create New Deviation")
    
    with st.form("deviation_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            deviation_type = st.selectbox(
                "Deviation Type",
                ["Process Parameter", "Machine Calibration", "Quality Tolerance", 
                 "Supplier Material", "Maintenance Deferral", "Production Re-routing"]
            )
            
            urgency = st.selectbox("Urgency Level", ["Low", "Medium", "High", "Critical"])
            
            impact_area = st.multiselect(
                "Impact Areas",
                ["Quality", "Safety", "Delivery", "Cost", "Compliance"],
                default=["Quality"]
            )
        
        with col2:
            plant_line = st.text_input("Plant/Line", "Plant A - Line 1")
            product_batch = st.text_input("Product/Batch", "PROD-001")
            parameter_affected = st.text_input("Parameter Affected", "Temperature")
            
            expected_duration = st.number_input(
                "Expected Duration (hours)", 
                min_value=1, max_value=720, value=24
            )
        
        st.subheader("Deviation Details")
        current_value = st.text_area("Current Value/Setting")
        requested_value = st.text_area("Requested Value/Setting")
        justification = st.text_area(
            "Business Justification",
            placeholder="Explain why this deviation is necessary..."
        )
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            submit_deviation = st.form_submit_button("Submit Deviation", type="primary")
        
        with col2:
            ai_assist = st.form_submit_button("AI Assistance")
        
        with col3:
            generate_sample = st.form_submit_button("Generate Sample Data")
        
        if generate_sample:
            generator = SampleDataGenerator()
            sample_data = generator.generate_deviation_sample()
            st.session_state.deviations.extend(sample_data)
            st.success(f"Generated {len(sample_data)} sample deviations!")
            st.rerun()
        
        if ai_assist:
            with st.spinner("AI analyzing deviation requirements..."):
                # AI assistance logic would go here
                st.info("AI assistance feature - would analyze justification and suggest improvements")
        
        if submit_deviation:
            # Create deviation record
            new_deviation = {
                "id": f"DEV-{len(st.session_state.deviations) + 1:03d}",
                "type": deviation_type,
                "urgency": urgency,
                "impact_areas": impact_area,
                "plant_line": plant_line,
                "product_batch": product_batch,
                "parameter_affected": parameter_affected,
                "expected_duration": expected_duration,
                "current_value": current_value,
                "requested_value": requested_value,
                "justification": justification,
                "status": "Draft",
                "created_date": datetime.now().isoformat(),
                "created_by": st.session_state.current_user,
                "risk_score": 0,
                "ai_analysis": None
            }
            
            st.session_state.deviations.append(new_deviation)
            st.success(f"Deviation {new_deviation['id']} created successfully!")
            st.rerun()


def render_approval_queue():
    """Approval queue based on user role."""
    st.header("Approval Queue")
    
    # Filter deviations based on user role and status
    role_based_filter = {
        "Plant Manager": ["Pending Plant Manager"],
        "Quality Head": ["Pending Quality Head"],
        "Production Supervisor": ["Pending Production Supervisor"],
        "Engineering Lead": ["Pending Engineering Lead"],
        "Supply Chain Lead": ["Pending Supply Chain Lead"],
        "Compliance Officer": ["Pending Compliance Review"]
    }
    
    relevant_statuses = role_based_filter.get(st.session_state.user_role, [])
    
    if relevant_statuses:
        pending_deviations = [
            d for d in st.session_state.deviations 
            if d.get("status") in relevant_statuses
        ]
        
        if pending_deviations:
            for deviation in pending_deviations:
                with st.expander(f"{deviation['id']} - {deviation['type']} - {deviation['urgency']}"):
                    col1, col2 = st.columns([3, 1])
                    
                    with col1:
                        st.write(f"**Description:** {deviation.get('description', 'N/A')}")
                        st.write(f"**Plant/Line:** {deviation.get('plant_line', 'N/A')}")
                        st.write(f"**Risk Score:** {deviation.get('risk_score', 'N/A')}")
                        st.write(f"**Created:** {deviation.get('created_date', 'N/A')}")
                    
                    with col2:
                        approve = st.button(f"Approve {deviation['id']}", key=f"approve_{deviation['id']}")
                        reject = st.button(f"Reject {deviation['id']}", key=f"reject_{deviation['id']}")
                        
                        if approve:
                            deviation["status"] = "Approved"
                            deviation["approved_by"] = st.session_state.current_user
                            deviation["approved_date"] = datetime.now().isoformat()
                            st.success(f"Approved {deviation['id']}")
                            st.rerun()
                        
                        if reject:
                            deviation["status"] = "Rejected"
                            deviation["rejected_by"] = st.session_state.current_user
                            deviation["rejected_date"] = datetime.now().isoformat()
                            st.error(f"Rejected {deviation['id']}")
                            st.rerun()
        else:
            st.info("No items pending your approval.")
    else:
        st.info("No approval items for your role.")


def render_ai_assistant():
    """AI-powered compliance and knowledge assistant."""
    st.header("AI Compliance Assistant")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        question = st.text_area(
            "Ask about compliance, SOPs, or regulations:",
            placeholder="e.g., What are the temperature requirements for food storage under FSSAI?"
        )
        
        ask_button = st.button("Get AI Assistance", type="primary")
        
        if ask_button and question:
            with st.spinner("AI analyzing your question..."):
                # This would integrate with the existing RAG system
                st.info("AI Assistant - This would use the existing RAG system to provide compliance answers with citations")
    
    with col2:
        st.subheader("Quick Actions")
        if st.button("Find Relevant SOPs"):
            st.info("Would search SOPs based on current deviation context")
        
        if st.button("Compliance Check"):
            st.info("Would run compliance analysis for current deviation")
        
        if st.button("Risk Assessment"):
            st.info("Would generate AI-powered risk assessment")


def render_analytics():
    """Analytics and reporting dashboard."""
    st.header("Analytics & Reporting")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Deviation Trends")
        # Placeholder for trend charts
        st.info("Trend analysis would go here - deviation types over time")
    
    with col2:
        st.subheader("Risk Distribution")
        # Placeholder for risk charts
        st.info("Risk score distribution chart would go here")
    
    st.subheader("Compliance Metrics")
    # Placeholder for compliance metrics
    st.info("Compliance rate, audit findings, etc. would go here")


def main():
    """Main application entry point."""
    load_dotenv()
    settings = get_settings()
    
    st.set_page_config(
        page_title="Manufacturing Deviation Management", 
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    st.title("Manufacturing Deviation Management System")
    ensure_session()
    
    render_user_profile()
    
    # Main navigation
    tabs = [
        "Dashboard", "Create Deviation", "Approval Queue", 
        "AI Assistant", "Analytics"
    ]
    
    dashboard_tab, create_tab, approval_tab, ai_tab, analytics_tab = st.tabs(tabs)
    
    with dashboard_tab:
        render_dashboard()
    
    with create_tab:
        render_deviation_creation()
    
    with approval_tab:
        render_approval_queue()
    
    with ai_tab:
        render_ai_assistant()
    
    with analytics_tab:
        render_analytics()


if __name__ == "__main__":
    main()
