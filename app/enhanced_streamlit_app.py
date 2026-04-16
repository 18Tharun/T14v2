from __future__ import annotations

"""
Enhanced Streamlit UI for Hackathon AI Solutions

This app provides a comprehensive interface for multiple AI solutions:
- RAG Assistant for document Q&A
- Prediction Agent for forecasting and analytics
- Classification Engine for text and document classification
- Optimization Engine for resource allocation and decision support
- Configuration management for quick problem statement switching
- Testing framework for AI solution validation

Key design goal:
- Make hackathon-time changes quick by exposing configuration in the sidebar
- Support multiple problem statements with easy switching
- Provide testing and validation capabilities
"""
import sys
import os

# Add project root to Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
from dotenv import load_dotenv
import json
import time
from typing import Dict, Any, List

# Import existing components
from app.ai.llm_factory import build_chat_llm, build_embeddings
from app.core.settings import get_settings
from app.rag.chunking import build_splitter
from app.rag.pinecone_store import PineconeConfig, PineconeIndexManager, to_documents
from app.rag.rag_graph import build_rag_graph, prompts_from_file
from app.status.checklist import completion_by_area, default_checklist, overall_completion

# Import new AI components
from app.ai.ai_manager import get_ai_manager, AIResult
from app.core.problem_config import get_config_manager, switch_problem_statement, get_active_config
from app.ai.test_framework import get_test_framework, TestResult

def ensure_session():
    """Initialize Streamlit session state keys used by the app."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "active_problem" not in st.session_state:
        st.session_state.active_problem = "manufacturing_deviation"
    if "test_results" not in st.session_state:
        st.session_state.test_results = []

def render_sidebar():
    """Render the enhanced sidebar with configuration options"""
    with st.sidebar:
        st.header("AI Solutions Configuration")
        
        # Problem Statement Selection
        st.subheader("Problem Statement")
        config_manager = get_config_manager()
        available_configs = config_manager.list_configs()
        
        current_config = st.selectbox(
            "Select Problem Statement",
            options=available_configs,
            index=available_configs.index(st.session_state.active_problem) if st.session_state.active_problem in available_configs else 0
        )
        
        if current_config != st.session_state.active_problem:
            if switch_problem_statement(current_config):
                st.session_state.active_problem = current_config
                st.success(f"Switched to: {current_config}")
                st.rerun()
        
        # Display current configuration info
        active_config = get_active_config()
        if active_config:
            st.info(f"**Domain**: {active_config.domain.value.title()}\n**Description**: {active_config.description}")
            
            # Show enabled solutions
            st.subheader("Enabled AI Solutions")
            ai_manager = get_ai_manager()
            available_solutions = ai_manager.get_available_solutions()
            
            for solution in available_solutions:
                with st.expander(f"{solution['name'].replace('_', ' ').title()} ({solution['type']})"):
                    st.write(f"**Type**: {solution['type']}")
                    st.write(f"**Priority**: {solution['priority']}")
                    if solution['config']:
                        st.write("**Configuration**:")
                        st.json(solution['config'])
        
        # AI Configuration
        st.subheader("AI Configuration")
        settings = get_settings()
        
        # RAG Configuration
        st.write("**RAG Settings**")
        namespace = st.text_input(
            "Corpus namespace", 
            value=settings.rag_namespace, 
            help="Pinecone namespace for document retrieval"
        )
        top_k = st.number_input("Top K", min_value=1, max_value=20, value=settings.rag_top_k, step=1)
        
        # Model Configuration
        st.write("**Model Settings**")
        temperature = st.slider("LLM Temperature", min_value=0.0, max_value=1.0, value=0.2, step=0.1)
        confidence_threshold = st.slider("Confidence Threshold", min_value=0.0, max_value=1.0, value=0.8, step=0.1)

def render_rag_interface():
    """Render RAG assistant interface"""
    st.subheader("RAG Compliance Assistant")
    
    # Chat interface
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Input
    if prompt := st.chat_input("Ask about compliance, regulations, or procedures..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Process with AI
        ai_manager = get_ai_manager()
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                result = ai_manager.process_request("compliance_query", {"question": prompt})
                
                if result.success:
                    st.markdown(result.data.get("answer", "I apologize, but I couldn't generate a response."))
                    
                    # Show sources if available
                    sources = result.data.get("sources", [])
                    if sources:
                        st.write("**Sources:**")
                        for source in sources[:3]:  # Show top 3 sources
                            st.write(f"- {source}")
                    
                    # Show confidence
                    if result.confidence:
                        st.write(f"**Confidence:** {result.confidence:.2%}")
                else:
                    st.error(f"Error: {result.error_message}")
        
        # Add assistant response to session state
        if result.success:
            st.session_state.messages.append({
                "role": "assistant", 
                "content": result.data.get("answer", "")
            })

def render_prediction_interface():
    """Render prediction agent interface"""
    st.subheader("Prediction & Analytics Agent")
    
    with st.form("prediction_form"):
        st.write("**Configure Prediction**")
        
        prediction_type = st.selectbox(
            "Prediction Type",
            options=["time_series", "classification", "anomaly_detection"],
            help="Type of prediction to perform"
        )
        
        time_horizon = st.number_input(
            "Time Horizon",
            min_value=1,
            max_value=30,
            value=7,
            help="Number of periods to predict"
        )
        
        st.write("**Input Data**")
        historical_data = st.text_area(
            "Historical Data (comma-separated)",
            placeholder="1.0, 1.2, 1.5, 1.8, 2.1, 2.0, 2.3",
            help="Historical time series data"
        )
        
        target_variable = st.text_input(
            "Target Variable",
            value="temperature_deviation",
            help="Name of the variable being predicted"
        )
        
        context = st.text_area(
            "Context (JSON format, optional)",
            placeholder='{"process": "pasteurization", "line": "production_a"}',
            help="Additional context for prediction"
        )
        
        submitted = st.form_submit_button("Run Prediction")
        
        if submitted:
            if not historical_data:
                st.error("Please provide historical data")
                return
            
            try:
                # Parse input data
                data_points = [float(x.strip()) for x in historical_data.split(",") if x.strip()]
                context_data = json.loads(context) if context else {}
                
                input_data = {
                    "historical_data": data_points,
                    "target_variable": target_variable,
                    "context": context_data
                }
                
                # Process prediction
                ai_manager = get_ai_manager()
                config = {
                    "prediction_type": prediction_type,
                    "time_horizon": time_horizon,
                    "confidence_threshold": 0.8
                }
                
                with st.spinner("Running prediction..."):
                    result = ai_manager.process_request("risk_assessment", input_data, **config)
                
                if result.success:
                    st.success("Prediction completed successfully!")
                    
                    # Display results
                    data = result.data
                    
                    # Predictions
                    if "predictions" in data:
                        st.write("**Predictions:**")
                        predictions = data["predictions"]
                        for i, pred in enumerate(predictions):
                            st.write(f"Period {i+1}: {pred}")
                    
                    # Confidence scores
                    if "confidence_scores" in data:
                        st.write("**Confidence Scores:**")
                        conf_scores = data["confidence_scores"]
                        for i, conf in enumerate(conf_scores):
                            st.write(f"Period {i+1}: {conf:.2%}")
                    
                    # Explanation
                    if "explanation" in data:
                        st.write("**Explanation:**")
                        st.write(data["explanation"])
                    
                    # Recommendations
                    if "recommendations" in data:
                        st.write("**Recommendations:**")
                        for rec in data["recommendations"]:
                            st.write(f"- {rec}")
                    
                    # Feature importance
                    if "feature_importance" in data:
                        st.write("**Feature Importance:**")
                        st.json(data["feature_importance"])
                    
                else:
                    st.error(f"Prediction failed: {result.error_message}")
                    
            except Exception as e:
                st.error(f"Error processing prediction: {str(e)}")

def render_classification_interface():
    """Render classification engine interface"""
    st.subheader("Classification Engine")
    
    with st.form("classification_form"):
        st.write("**Configure Classification**")
        
        classification_type = st.selectbox(
            "Classification Type",
            options=["text_classification", "sentiment_analysis", "document_categorization", "risk_classification"],
            help="Type of classification to perform"
        )
        
        st.write("**Input Text**")
        text_input = st.text_area(
            "Text to Classify",
            placeholder="Enter the text you want to classify...",
            height=150
        )
        
        metadata = st.text_area(
            "Metadata (JSON format, optional)",
            placeholder='{"document_type": "report", "author": "system"}',
            help="Additional metadata for classification"
        )
        
        submitted = st.form_submit_button("Classify Text")
        
        if submitted:
            if not text_input:
                st.error("Please provide text to classify")
                return
            
            try:
                metadata_data = json.loads(metadata) if metadata else {}
                
                input_data = {
                    "text": text_input,
                    "metadata": metadata_data
                }
                
                # Process classification
                ai_manager = get_ai_manager()
                
                with st.spinner("Classifying text..."):
                    result = ai_manager.process_request("deviation_classification", input_data)
                
                if result.success:
                    st.success("Classification completed successfully!")
                    
                    # Display results
                    data = result.data
                    
                    # Primary classification
                    if "predicted_class" in data:
                        st.write("**Predicted Class:**")
                        st.write(f"{data['predicted_class'].replace('_', ' ').title()}")
                    
                    # Confidence scores
                    if "confidence_scores" in data:
                        st.write("**Confidence Scores:**")
                        conf_scores = data["confidence_scores"]
                        for class_name, score in conf_scores.items():
                            st.write(f"{class_name.replace('_', ' ').title()}: {score:.2%}")
                    
                    # Explanation
                    if "explanation" in data:
                        st.write("**Explanation:**")
                        st.write(data["explanation"])
                    
                    # Key features
                    if "key_features" in data:
                        st.write("**Key Features:**")
                        for feature in data["key_features"]:
                            st.write(f"- {feature}")
                    
                    # Alternative classes
                    if "alternative_classes" in data:
                        st.write("**Alternative Classes:**")
                        for alt_class in data["alternative_classes"]:
                            st.write(f"- {alt_class.replace('_', ' ').title()}")
                    
                else:
                    st.error(f"Classification failed: {result.error_message}")
                    
            except Exception as e:
                st.error(f"Error processing classification: {str(e)}")

def render_optimization_interface():
    """Render optimization engine interface"""
    st.subheader("Optimization Engine")
    
    with st.form("optimization_form"):
        st.write("**Configure Optimization**")
        
        optimization_type = st.selectbox(
            "Optimization Type",
            options=["resource_allocation", "cost_optimization", "scheduling", "efficiency", "quality"],
            help="Type of optimization to perform"
        )
        
        objective = st.selectbox(
            "Objective",
            options=["minimize_cost", "maximize_utilization", "maximize_quality", "balanced"],
            help="Optimization objective"
        )
        
        st.write("**Resources**")
        resources_text = st.text_area(
            "Available Resources (JSON format)",
            placeholder='{"labor": 100, "equipment": 50, "materials": 200}',
            help="Available resources and their capacities"
        )
        
        st.write("**Demands**")
        demands_text = st.text_area(
            "Demands (JSON format)",
            placeholder='[{"id": "order1", "resources": {"labor": 20}, "priority": 1}]',
            help="List of demands to satisfy"
        )
        
        submitted = st.form_submit_button("Run Optimization")
        
        if submitted:
            if not resources_text or not demands_text:
                st.error("Please provide both resources and demands")
                return
            
            try:
                resources = json.loads(resources_text)
                demands = json.loads(demands_text)
                
                input_data = {
                    "resources": resources,
                    "demands": demands
                }
                
                # Process optimization
                ai_manager = get_ai_manager()
                
                with st.spinner("Running optimization..."):
                    result = ai_manager.process_request("resource_optimization", input_data)
                
                if result.success:
                    st.success("Optimization completed successfully!")
                    
                    # Display results
                    data = result.data
                    
                    # Optimal solution
                    if "optimal_solution" in data:
                        st.write("**Optimal Solution:**")
                        st.json(data["optimal_solution"])
                    
                    # Objective value
                    if "objective_value" in data:
                        st.write(f"**Objective Value:** {data['objective_value']:.4f}")
                    
                    # Improvement
                    if "improvement_percentage" in data:
                        st.write(f"**Improvement:** {data['improvement_percentage']:.2f}%")
                    
                    # Explanation
                    if "explanation" in data:
                        st.write("**Explanation:**")
                        st.write(data["explanation"])
                    
                    # Recommendations
                    if "recommendations" in data:
                        st.write("**Recommendations:**")
                        for rec in data["recommendations"]:
                            st.write(f"- {rec}")
                    
                    # Sensitivity analysis
                    if "sensitivity_analysis" in data:
                        st.write("**Sensitivity Analysis:**")
                        st.json(data["sensitivity_analysis"])
                    
                else:
                    st.error(f"Optimization failed: {result.error_message}")
                    
            except Exception as e:
                st.error(f"Error processing optimization: {str(e)}")

def render_testing_interface():
    """Render testing framework interface"""
    st.subheader("AI Solutions Testing")
    
    # Test suite selection
    test_framework = get_test_framework()
    available_suites = test_framework.list_test_suites()
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        selected_suite = st.selectbox(
            "Select Test Suite",
            options=available_suites,
            help="Choose test suite to run"
        )
    
    with col2:
        run_tests = st.button("Run Tests", type="primary")
    
    if run_tests:
        with st.spinner(f"Running test suite: {selected_suite}"):
            try:
                results = test_framework.run_test_suite(selected_suite)
                st.session_state.test_results = results
                
                # Generate report
                report = test_framework.generate_test_report(results)
                
                # Display summary
                st.success("Tests completed!")
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Tests", report["summary"]["total_tests"])
                with col2:
                    st.metric("Passed", report["summary"]["passed"])
                with col3:
                    st.metric("Pass Rate", f"{report['summary']['pass_rate']:.1f}%")
                
                # Show failed tests
                if report["failed_tests"]:
                    st.error("**Failed Tests:**")
                    for failed in report["failed_tests"]:
                        st.write(f"- {failed['name']}: {failed['error']}")
                
                # Detailed results
                with st.expander("Detailed Results"):
                    for result in results:
                        status = "Passed" if result.passed else "Failed"
                        st.write(f"- **{result.test_name}**: {status} ({result.execution_time:.2f}s)")
                
                # Store report for download
                st.session_state.last_test_report = report
                
            except Exception as e:
                st.error(f"Error running tests: {str(e)}")
    
    # Display previous results if available
    if st.session_state.test_results:
        st.write("**Recent Test Results:**")
        for result in st.session_state.test_results[-5:]:  # Show last 5 results
            status_icon = " Passed" if result.passed else " Failed"
            st.write(f"- {result.test_name}{status_icon}")
    
    # Download report
    if "last_test_report" in st.session_state:
        if st.button("Download Test Report"):
            report_json = json.dumps(st.session_state.last_test_report, indent=2)
            st.download_button(
                label="Download JSON Report",
                data=report_json,
                file_name=f"test_report_{selected_suite}_{int(time.time())}.json",
                mime="application/json"
            )

def render_status_interface():
    """Render project status interface"""
    st.subheader("Project Completion Status")
    
    # Original status functionality
    items = default_checklist()
    overall = overall_completion(items)
    st.progress(int(overall))
    st.write(f"Overall completion: **{overall:.1f}%**")
    
    st.markdown("### Completion by area")
    by_area = completion_by_area(items)
    for area, pct in sorted(by_area.items()):
        st.write(f"- **{area}**: {pct:.1f}%")
    
    with st.expander("Checklist details"):
        for it in items:
            st.write(f"- [{'x' if it.done else ' '}] {it.area} - {it.name}")
    
    # AI Solutions Status
    st.markdown("### AI Solutions Status")
    ai_manager = get_ai_manager()
    available_solutions = ai_manager.get_available_solutions()
    
    if available_solutions:
        for solution in available_solutions:
            status = "Enabled" if solution.get("enabled", True) else "Disabled"
            st.write(f"- **{solution['name'].replace('_', ' ').title()}**: {status}")
    else:
        st.write("No AI solutions currently configured")

def main():
    """Main application entrypoint"""
    load_dotenv()
    
    st.set_page_config(
        page_title="Hackathon AI Solutions Platform", 
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    st.title("Hackathon AI Solutions Platform")
    st.markdown("*Modular, configurable AI solutions for hackathon problem statements*")
    
    ensure_session()
    
    # Render sidebar
    render_sidebar()
    
    # Main tabs
    tab_rag, tab_prediction, tab_classification, tab_optimization, tab_testing, tab_status = st.tabs([
        "RAG Assistant", "Prediction", "Classification", "Optimization", "Testing", "Status"
    ])
    
    with tab_rag:
        render_rag_interface()
    
    with tab_prediction:
        render_prediction_interface()
    
    with tab_classification:
        render_classification_interface()
    
    with tab_optimization:
        render_optimization_interface()
    
    with tab_testing:
        render_testing_interface()
    
    with tab_status:
        render_status_interface()

if __name__ == "__main__":
    main()
