from __future__ import annotations

"""
Main Manufacturing Deviation Management Application

This is the primary entry point for the MVP application that replaces the generic RAG interface
with a comprehensive manufacturing deviation management system.

Key Features:
- Business process-focused UI (hides technical RAG configuration)
- Multi-step approval workflows
- AI-powered analysis and recommendations
- Role-based access control
- Sample data generation for demos
"""

import sys
import os
from datetime import datetime

# Add project root to Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
from dotenv import load_dotenv

from app.core.settings import get_settings
from app.ui.manufacturing_dashboard import main as dashboard_main
from app.ui.sample_data_generator import SampleDataGenerator
from app.ui.deviation_workflow import DeviationWorkflow


def initialize_sample_data():
    """Initialize sample data for MVP demo if not already present."""
    if "sample_data_loaded" not in st.session_state:
        generator = SampleDataGenerator()
        
        # Generate sample deviations
        sample_deviations = generator.generate_deviation_sample(15)
        
        # Generate sample SOPs and regulations
        sample_sops = generator.generate_sop_documents()
        
        # Store in session state
        st.session_state.deviations = sample_deviations
        st.session_state.sop_documents = sample_sops
        st.session_state.sample_data_loaded = True
        
        st.success(f"Loaded {len(sample_deviations)} sample deviations and {len(sample_sops)} SOP documents for demo!")


def render_admin_panel():
    """Admin panel for data management and system configuration."""
    st.sidebar.markdown("---")
    st.sidebar.subheader("Admin Panel")
    
    if st.sidebar.button("Generate New Sample Data"):
        generator = SampleDataGenerator()
        new_deviations = generator.generate_deviation_sample(5)
        st.session_state.deviations.extend(new_deviations)
        st.sidebar.success(f"Added {len(new_deviations)} new deviations!")
        st.rerun()
    
    if st.sidebar.button("Clear All Data"):
        st.session_state.deviations = []
        st.session_state.sample_data_loaded = False
        st.sidebar.success("All data cleared!")
        st.rerun()
    
    if st.sidebar.button("Load Initial Data"):
        st.session_state.sample_data_loaded = False
        initialize_sample_data()
        st.rerun()
    
    st.sidebar.markdown("---")
    st.sidebar.subheader("System Info")
    settings = get_settings()
    st.sidebar.write(f"**Chat Model:** {settings.openai_chat_model}")
    st.sidebar.write(f"**Embeddings:** {settings.openai_embeddings_model}")
    st.sidebar.write(f"**Vector DB:** Pinecone")
    
    # Show data counts
    if hasattr(st.session_state, 'deviations'):
        st.sidebar.write(f"**Deviations:** {len(st.session_state.deviations)}")
    if hasattr(st.session_state, 'sop_documents'):
        st.sidebar.write(f"**SOPs:** {len(st.session_state.sop_documents)}")


def render_ai_systems_info():
    """Display information about AI systems implemented."""
    with st.expander("AI Systems Overview", expanded=False):
        st.markdown("""
        ### AI Systems Implemented in This MVP
        
        **1. RAG-Based Compliance Assistant**
        - Semantic search over SOPs and FSSAI regulations
        - Context-aware compliance answers with citations
        - Supports manufacturing-specific terminology
        
        **2. Deviation Justification Generator**
        - Auto-drafts comprehensive justifications
        - Maps to historical patterns and compliance requirements
        - Provides structured, audit-ready documentation
        
        **3. Risk Assessment Engine**
        - Multi-dimensional risk scoring (Quality, Safety, Delivery, Compliance)
        - Consistent evaluation across deviation types
        - AI-powered risk mitigation recommendations
        
        **4. Approval Workflow Optimizer**
        - Intelligent routing based on deviation characteristics
        - Dynamic approval chain determination
        - Escalation recommendations for high-risk items
        
        **5. Impact Analysis System**
        - Comprehensive business impact assessment
        - Production, financial, and customer impact analysis
        - Quantitative and qualitative impact metrics
        """)


def main():
    """Main application entry point."""
    load_dotenv()
    settings = get_settings()
    
    # Configure Streamlit page
    st.set_page_config(
        page_title="Manufacturing Deviation Management - MVP",
        layout="wide",
        page_icon="factory",
        initial_sidebar_state="expanded"
    )
    
    # Initialize session state
    if "current_app" not in st.session_state:
        st.session_state.current_app = "manufacturing"
    
    # App selection (for demo purposes - can switch between original RAG and new manufacturing app)
    st.sidebar.title("Application Selection")
    app_choice = st.sidebar.radio(
        "Choose Application:",
        ["Manufacturing Deviation System", "Original RAG System"],
        index=0 if st.session_state.current_app == "manufacturing" else 1
    )
    
    if app_choice == "Manufacturing Deviation System":
        st.session_state.current_app = "manufacturing"
        
        # Initialize sample data for demo
        initialize_sample_data()
        
        # Render admin panel
        render_admin_panel()
        
        # Render AI systems info
        render_ai_systems_info()
        
        # Run manufacturing dashboard
        dashboard_main()
        
    else:
        st.session_state.current_app = "rag"
        # Fall back to original RAG system
        from app.streamlit_app import main as rag_main
        rag_main()
    
    # Footer
    st.sidebar.markdown("---")
    st.sidebar.markdown("""
    **MVP Features Demonstrated:**
    - Business process-focused UI
    - AI-powered workflow automation
    - Multi-step approval chains
    - Risk assessment and compliance
    - Sample data generation
    - Audit trail documentation
    """)


if __name__ == "__main__":
    main()
