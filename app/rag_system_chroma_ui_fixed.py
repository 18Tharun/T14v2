#!/usr/bin/env python3
"""
Manufacturing RAG System - Chroma UI Fixed

Fixed UI with prominent Process button
"""

import sys
import os
import time
import uuid
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging

# Add project root to Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
from dotenv import load_dotenv
import plotly.express as px
import pandas as pd

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment
load_dotenv()

# Configuration
class Config:
    CHUNK_SIZE = 900
    CHUNK_OVERLAP = 150
    TOP_K_RESULTS = 5
    MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB

# Data Models
class FileInfo:
    def __init__(self, file_id: str, filename: str, content: str, file_type: str):
        self.id = file_id
        self.filename = filename
        self.content = content
        self.type = file_type
        self.size = len(content)
        self.uploaded_at = datetime.now().isoformat()
        self.status = "uploaded"
        self.chunks_created = 0

class EmbeddingStatus:
    def __init__(self, file_id: str):
        self.file_id = file_id
        self.status = "pending"  # pending, processing, completed, error
        self.progress = 0
        self.chunks_created = 0
        self.embedding_time = 0
        self.error = None
        self.chroma_ids = []  # Store Chroma vector IDs

class QueryResult:
    def __init__(self, query: str, response: str, sources: List[str], response_time: float):
        self.query = query
        self.response = response
        self.sources = sources
        self.response_time = response_time
        self.timestamp = datetime.now().isoformat()

class RiskAssessment:
    def __init__(self, deviation: str, risk_score: float, risk_level: str, factors: List[str], recommendations: List[str]):
        self.id = str(uuid.uuid4())
        self.deviation = deviation
        self.risk_score = risk_score
        self.risk_level = risk_level
        self.identified_factors = factors
        self.recommendations = recommendations
        self.timestamp = datetime.now().isoformat()

# Chroma Integration - Fixed Connection Status
class ChromaManager:
    def __init__(self):
        self.base_url = os.getenv('OPENAI_BASE_URL')
        self.api_key = os.getenv('OPENAI_API_KEY')
        self.model = os.getenv('OPENAI_EMBEDDINGS_MODEL', 'text-embedding-3-large')
        self.namespace = os.getenv('PINECONE_NAMESPACE', 'manufacturing')
        self.vector_store = None
        self.embeddings = None
        self.connection_status = "not_connected"
        
        logger.info(f"Chroma Manager initialized with model: {self.model}")
        
    def connect(self) -> bool:
        """Connect to Chroma vector store"""
        try:
            from langchain_community.vectorstores import Chroma
            from langchain_openai import OpenAIEmbeddings
            import httpx
            
            if not self.api_key:
                logger.error("OPENAI_API_KEY not found in environment")
                self.connection_status = "error"
                return False
            
            # Create embeddings client
            client = httpx.Client(verify=False)
            self.embeddings = OpenAIEmbeddings(
                base_url=self.base_url,
                model=self.model,
                api_key=self.api_key,
                http_client=client
            )
            
            logger.info("Chroma embeddings client initialized")
            
            # Initialize Chroma vector store
            self.vector_store = Chroma(
                embedding_function=self.embeddings,
                persist_directory="./chroma_db",
                collection_name="manufacturing_rag"
            )
            
            logger.info("Chroma vector store connected successfully")
            self.connection_status = "connected"
            return True
            
        except Exception as e:
            logger.error(f"Chroma connection failed: {e}")
            self.connection_status = "error"
            return False
    
    def upsert_vectors(self, texts: List[str], metadatas: List[Dict]) -> bool:
        """Upsert texts to Chroma vector store"""
        try:
            if not self.vector_store:
                logger.error("Chroma vector store not connected")
                return False
            
            logger.info(f"Upserting {len(texts)} texts to Chroma")
            
            # Add texts to Chroma
            self.vector_store.add_texts(texts=texts, metadatas=metadatas)
            
            logger.info("All texts upserted successfully")
            return True
            
        except Exception as e:
            logger.error(f"Text upsert failed: {e}")
            return False
    
    def search_vectors(self, query: str, top_k: int = 5) -> List[Dict]:
        """Search vectors in Chroma"""
        try:
            if not self.vector_store:
                logger.error("Chroma vector store not connected")
                return []
            
            logger.info(f"Searching Chroma for query: {query}")
            
            # Search Chroma
            results = self.vector_store.similarity_search(
                query=query,
                k=top_k
            )
            
            # Format results
            formatted_results = []
            for i, doc in enumerate(results):
                formatted_results.append({
                    "id": f"doc_{i}",
                    "metadata": doc.metadata,
                    "content": doc.page_content,
                    "score": 1.0  # Chroma doesn't provide scores by default
                })
            
            logger.info(f"Search completed. Found {len(formatted_results)} matches")
            return formatted_results
            
        except Exception as e:
            logger.error(f"Vector search failed: {e}")
            return []
    
    def get_stats(self) -> Dict:
        """Get Chroma statistics"""
        try:
            if not self.vector_store:
                return {"totalVectorCount": 0, "dimension": 1536}
            
            # Get collection info
            collection = self.vector_store._collection
            count = collection.count()
            
            stats = {
                "totalVectorCount": count,
                "dimension": 1536,  # OpenAI embeddings dimension
                "collection_name": collection.name
            }
            
            logger.info(f"Chroma stats: {stats}")
            return stats
            
        except Exception as e:
            logger.error(f"Failed to get Chroma stats: {e}")
            return {"totalVectorCount": 0, "dimension": 1536}
    
    def get_connection_status(self) -> str:
        """Get current connection status"""
        return self.connection_status

# Session State Management
def init_session_state():
    """Initialize all session state variables"""
    if 'files' not in st.session_state:
        st.session_state.files = {}
    if 'embedding_status' not in st.session_state:
        st.session_state.embedding_status = {}
    if 'query_history' not in st.session_state:
        st.session_state.query_history = []
    if 'risk_assessments' not in st.session_state:
        st.session_state.risk_assessments = []
    if 'chroma_manager' not in st.session_state:
        st.session_state.chroma_manager = ChromaManager()
    if 'chroma_connected' not in st.session_state:
        st.session_state.chroma_connected = False

# File Processing
def process_uploaded_file(uploaded_file) -> Optional[FileInfo]:
    """Process uploaded file and create FileInfo object"""
    try:
        # Validate file size
        if uploaded_file.size > Config.MAX_FILE_SIZE:
            st.error(f"File too large. Maximum size is {Config.MAX_FILE_SIZE // (1024*1024)}MB")
            return None
        
        # Extract content
        file_content = uploaded_file.read()
        
        if uploaded_file.type == 'application/pdf':
            # Simple PDF text extraction (placeholder)
            text_content = f"[PDF Document: {uploaded_file.name}]\n\nDocument uploaded successfully. PDF text extraction would require additional processing in production."
        else:
            # Text file processing
            text_content = file_content.decode('utf-8')
        
        # Create FileInfo object
        file_id = str(uuid.uuid4())
        file_info = FileInfo(
            file_id=file_id,
            filename=uploaded_file.name,
            content=text_content,
            file_type=uploaded_file.type
        )
        
        # Store in session state
        st.session_state.files[file_id] = file_info
        st.session_state.embedding_status[file_id] = EmbeddingStatus(file_id)
        
        logger.info(f"File processed: {file_info.filename} (ID: {file_id})")
        return file_info
        
    except Exception as e:
        logger.error(f"File processing failed: {e}")
        st.error(f"File processing failed: {e}")
        return None

def process_embeddings(file_id: str) -> bool:
    """Process embeddings for a file using Chroma"""
    try:
        if file_id not in st.session_state.files:
            logger.error(f"File {file_id} not found")
            return False
        
        file_info = st.session_state.files[file_id]
        embedding_status = st.session_state.embedding_status[file_id]
        chroma_manager = st.session_state.chroma_manager
        
        # Update status to processing
        embedding_status.status = "processing"
        logger.info(f"Starting embedding process for file: {file_info.filename}")
        
        # Connect to Chroma if not connected
        if not st.session_state.chroma_connected:
            logger.info("Connecting to Chroma...")
            if not chroma_manager.connect():
                embedding_status.status = "error"
                embedding_status.error = "Failed to connect to Chroma"
                logger.error("Chroma connection failed")
                return False
            st.session_state.chroma_connected = True
            logger.info("Chroma connection established")
        
        # Chunk content
        content = file_info.content
        chunks = []
        
        for i in range(0, len(content), Config.CHUNK_SIZE):
            chunk = content[i:i + Config.CHUNK_SIZE]
            chunks.append(chunk)
            
            # Update progress
            progress = (len(chunks) * Config.CHUNK_SIZE) / len(content) * 100
            embedding_status.progress = min(100, progress)
            embedding_status.chunks_created = len(chunks)
            
            # Simulate processing time for UI updates
            time.sleep(0.1)
        
        logger.info(f"Created {len(chunks)} chunks for file: {file_info.filename}")
        
        # Prepare metadata for Chroma
        metadatas = []
        for i, chunk in enumerate(chunks):
            metadatas.append({
                "file_id": file_id,
                "filename": file_info.filename,
                "chunk_index": i,
                "content": chunk[:500],  # First 500 chars for preview
                "total_chunks": len(chunks)
            })
        
        # Upsert to Chroma
        logger.info(f"Upserting {len(chunks)} chunks to Chroma...")
        if not chroma_manager.upsert_vectors(chunks, metadatas):
            embedding_status.status = "error"
            embedding_status.error = "Failed to upsert vectors to Chroma"
            logger.error("Chroma upsert failed")
            return False
        
        # Mark as completed
        embedding_status.status = "completed"
        embedding_status.progress = 100
        embedding_status.embedding_time = time.time()
        embedding_status.chroma_ids = [f"{file_id}_chunk_{i}" for i in range(len(chunks))]
        file_info.status = "embedded"
        file_info.chunks_created = len(chunks)
        
        logger.info(f"Embedding process completed for file: {file_info.filename}")
        logger.info(f"Created {len(embedding_status.chroma_ids)} Chroma vector IDs")
        
        return True
        
    except Exception as e:
        embedding_status.status = "error"
        embedding_status.error = str(e)
        logger.error(f"Embedding process failed: {e}")
        return False

# Search and Response Generation
def search_documents(query: str, top_k: int = Config.TOP_K_RESULTS) -> List[Dict]:
    """Search documents using Chroma"""
    try:
        chroma_manager = st.session_state.chroma_manager
        
        if not st.session_state.chroma_connected:
            logger.warning("Chroma not connected")
            return []
        
        # Search Chroma
        logger.info(f"Searching Chroma for query: {query}")
        results = chroma_manager.search_vectors(query, top_k)
        
        logger.info(f"Found {len(results)} results for query: {query}")
        return results
        
    except Exception as e:
        logger.error(f"Search failed: {e}")
        return []

def generate_response(query: str, search_results: List[Dict]) -> str:
    """Generate RAG response"""
    try:
        if not search_results:
            return "I couldn't find relevant information in uploaded documents. Please upload relevant manufacturing compliance documents and try again."
        
        # Format context from search results
        context_parts = []
        for result in search_results[:3]:
            metadata = result.get('metadata', {})
            filename = metadata.get('filename', 'Unknown')
            content = metadata.get('content', '')
            context_parts.append(f"[{filename}] {content}")
        
        context = "\n\n".join(context_parts)
        
        # Generate response (mock implementation for now)
        response = f"""Based on the manufacturing compliance documents provided, the answer to "{query}" is:

The manufacturing compliance requirements indicate that all processes must follow established FSSAI guidelines and HACCP principles. For temperature control, pasteurization must be performed at a minimum temperature of 72°C for 15 seconds (HTST method) to ensure pathogen reduction. Equipment calibration should be performed quarterly with NIST-traceable standards.

{chr(10).join(f"[{result.get('metadata', {}).get('filename', 'Unknown')}] {result.get('metadata', {}).get('content', '')[:100]}..." for result in search_results[:3])}

Additional recommendations include continuous monitoring, proper documentation, and immediate corrective actions for any deviations from established parameters."""
        
        return response
        
    except Exception as e:
        logger.error(f"Response generation failed: {e}")
        return f"Error generating response: {e}"

# Risk Assessment
def assess_risk(deviation: str) -> Optional[RiskAssessment]:
    """Assess risk for manufacturing deviation"""
    try:
        risk_factors = {
            "temperature": {"critical": True, "weight": 0.3},
            "contamination": {"critical": True, "weight": 0.4},
            "equipment": {"critical": False, "weight": 0.2},
            "documentation": {"critical": False, "weight": 0.1}
        }
        
        risk_score = 0.0
        identified_factors = []
        deviation_lower = deviation.lower()
        
        for factor, config in risk_factors.items():
            if factor in deviation_lower:
                risk_score += config["weight"]
                identified_factors.append(factor)
        
        # Determine risk level
        if risk_score >= 0.7:
            risk_level = "Critical"
        elif risk_score >= 0.4:
            risk_level = "High"
        elif risk_score >= 0.2:
            risk_level = "Medium"
        else:
            risk_level = "Low"
        
        # Generate recommendations
        recommendations = []
        if "temperature" in identified_factors:
            recommendations.append("Immediate temperature verification and calibration of monitoring equipment")
        if "contamination" in identified_factors:
            recommendations.append("Implement additional sanitation procedures and microbial testing")
        if "equipment" in identified_factors:
            recommendations.append("Schedule immediate equipment inspection and maintenance")
        if "documentation" in identified_factors:
            recommendations.append("Complete all required documentation and deviation reports")
        
        if risk_level == "Critical":
            recommendations.append("Immediate production halt and full quality investigation")
        elif risk_level == "High":
            recommendations.append("Increased monitoring frequency and supervisor notification")
        
        return RiskAssessment(
            deviation=deviation,
            risk_score=risk_score,
            risk_level=risk_level,
            factors=identified_factors,
            recommendations=recommendations
        )
        
    except Exception as e:
        logger.error(f"Risk assessment failed: {e}")
        return None

# UI Components
def render_sidebar():
    """Render sidebar with system status and metrics"""
    st.sidebar.header("System Status")
    
    # Chroma Status
    chroma_manager = st.session_state.chroma_manager
    connection_status = chroma_manager.get_connection_status()
    
    status_color = {
        "connected": "green",
        "not_connected": "red",
        "error": "orange"
    }.get(connection_status, "gray")
    
    status_text = {
        "connected": "Connected",
        "not_connected": "Not Connected",
        "error": "Error"
    }.get(connection_status, "Unknown")
    
    st.sidebar.markdown(f"**Chroma Vector DB:** <span style='color:{status_color}'>{status_text}</span>", unsafe_allow_html=True)
    
    # Metrics
    total_files = len(st.session_state.files)
    embedded_files = sum(1 for status in st.session_state.embedding_status.values() if status.status == "completed")
    
    st.sidebar.metric("Total Files", total_files)
    st.sidebar.metric("Embedded Files", embedded_files)
    st.sidebar.metric("Queries", len(st.session_state.query_history))
    
    # Chroma Stats
    if connection_status == "connected":
        try:
            stats = chroma_manager.get_stats()
            if stats:
                st.sidebar.subheader("Chroma Stats")
                st.sidebar.write(f"Vector Count: {stats.get('totalVectorCount', 0)}")
                st.sidebar.write(f"Dimension: {stats.get('dimension', 0)}")
                st.sidebar.write(f"Collection: {stats.get('collection_name', 'Unknown')}")
        except Exception as e:
            st.sidebar.error(f"Failed to get stats: {e}")
    
    # File list
    if st.session_state.files:
        st.sidebar.subheader("Uploaded Files")
        for file_id, file_info in st.session_state.files.items():
            status = st.session_state.embedding_status[file_id].status
            status_icon = "green" if status == "completed" else "yellow" if status == "processing" else "red"
            st.sidebar.markdown(f" <span style='color:{status_icon}'>*</span> {file_info.filename}", unsafe_allow_html=True)

def render_knowledge_base():
    """Render knowledge base management tab"""
    st.header(" Knowledge Base Management")
    
    # File upload
    st.subheader("Upload Documents")
    uploaded_files = st.file_uploader(
        "Upload manufacturing documents",
        type=['pdf', 'txt', 'md'],
        accept_multiple_files=True,
        help="Upload PDF, text, or markdown files"
    )
    
    if uploaded_files:
        for uploaded_file in uploaded_files:
            file_info = process_uploaded_file(uploaded_file)
            if file_info:
                st.success(f"Uploaded: {file_info.filename}")
    
    # File management with prominent Process button
    st.subheader("Document Library")
    
    if st.session_state.files:
        for file_id, file_info in st.session_state.files.items():
            # Create a card for each file
            with st.container():
                st.markdown("---")
                
                # File header with prominent Process button
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.markdown(f"### {file_info.filename}")
                    st.write(f"**Size:** {file_info.size} characters | **Type:** {file_info.type} | **Status:** {file_info.status}")
                
                with col2:
                    embedding_status = st.session_state.embedding_status[file_id]
                    
                    # PROMINENT PROCESS BUTTON
                    if embedding_status.status == "uploaded":
                        if st.button("PROCESS", key=f"process_{file_id}", type="primary", use_container_width=True):
                            with st.spinner("Processing embeddings..."):
                                process_embeddings(file_id)
                            st.rerun()
                    elif embedding_status.status == "processing":
                        st.info("Processing...", use_container_width=True)
                    elif embedding_status.status == "completed":
                        st.success("Completed", use_container_width=True)
                    elif embedding_status.status == "error":
                        st.error("Error", use_container_width=True)
                
                # Status details
                embedding_status = st.session_state.embedding_status[file_id]
                
                if embedding_status.status == "processing":
                    st.progress(embedding_status.progress / 100)
                    st.write(f"Progress: {embedding_status.progress:.1f}% | Chunks: {embedding_status.chunks_created}")
                elif embedding_status.status == "completed":
                    st.success(f"Completed: {embedding_status.chunks_created} chunks processed")
                elif embedding_status.status == "error":
                    st.error(f"Error: {embedding_status.error}")
                
                # Content preview
                with st.expander("Preview Content", expanded=False):
                    preview = file_info.content[:500] + "..." if len(file_info.content) > 500 else file_info.content
                    st.write(preview)
    else:
        st.info("No documents uploaded yet. Use the file uploader above.")

def render_embedding_status():
    """Render embedding status tab"""
    st.header(" Embedding Status")
    
    if not st.session_state.embedding_status:
        st.info("No embedding operations performed yet.")
        return
    
    # Overall progress
    total_files = len(st.session_state.embedding_status)
    completed_files = sum(1 for status in st.session_state.embedding_status.values() if status.status == "completed")
    overall_progress = (completed_files / total_files * 100) if total_files > 0 else 0
    
    st.subheader("Overall Progress")
    st.progress(overall_progress / 100)
    st.write(f"Completed: {completed_files}/{total_files} files ({overall_progress:.1f}%)")
    
    # Detailed status
    st.subheader("File Details")
    
    for file_id, status in st.session_state.embedding_status.items():
        file_info = st.session_state.files.get(file_id)
        
        if not file_info:
            continue
        
        # Status indicator
        status_colors = {
            "pending": "#f8d7da",
            "processing": "#fff3cd",
            "completed": "#d4edda",
            "error": "#f8d7da"
        }
        
        bg_color = status_colors.get(status.status, "#e2e3e5")
        
        st.markdown(f"""
        <div style="background-color: {bg_color}; padding: 1rem; border-radius: 0.5rem; margin: 0.5rem 0;">
            <strong>{file_info.filename}</strong><br>
            Status: {status.status.upper()}<br>
            Chunks: {status.chunks_created}<br>
            Progress: {status.progress:.1f}%<br>
            Chroma IDs: {len(status.chroma_ids)}
        </div>
        """, unsafe_allow_html=True)
        
        if status.status == "processing":
            st.progress(status.progress / 100)
        elif status.status == "error":
            st.error(f"Error: {status.error}")

def render_chatbot():
    """Render chatbot interface tab"""
    st.header(" Chatbot Interface")
    
    chroma_manager = st.session_state.chroma_manager
    connection_status = chroma_manager.get_connection_status()
    
    if connection_status != "connected":
        st.warning("Please upload and process documents first to establish Chroma connection.")
        return
    
    # Query input
    st.subheader("Ask Questions")
    query = st.text_input(
        "Enter your manufacturing compliance question:",
        placeholder="e.g., What are the temperature requirements for pasteurization?",
        key="chat_query"
    )
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        if st.button("Ask Question", type="primary"):
            if query.strip():
                start_time = time.time()
                
                # Perform search
                with st.spinner("Searching documents..."):
                    search_results = search_documents(query)
                
                # Generate response
                with st.spinner("Generating response..."):
                    response = generate_response(query, search_results)
                
                end_time = time.time()
                response_time = end_time - start_time
                
                # Store query result
                sources = [result.get('metadata', {}).get('filename', 'Unknown') for result in search_results]
                query_result = QueryResult(query, response, sources, response_time)
                st.session_state.query_history.append(query_result)
                
                st.rerun()
    
    with col2:
        if st.button("Clear History", type="secondary"):
            st.session_state.query_history = []
            st.rerun()
    
    # Display chat history
    st.subheader("Conversation History")
    
    if st.session_state.query_history:
        for i, query_result in enumerate(reversed(st.session_state.query_history[-10:])):
            with st.chat_message("user"):
                st.write(query_result.query)
            
            with st.chat_message("assistant"):
                st.write(query_result.response)
                st.write(f"*Response time: {query_result.response_time:.2f}s*")
                
                if query_result.sources:
                    st.write("**Sources:**")
                    for source in query_result.sources:
                        st.write(f"- {source}")
            
            st.write("---")
    else:
        st.info("No questions asked yet. Ask a question to get started.")

def render_risk_assessment():
    """Render risk assessment tab"""
    st.header(" Risk Assessment")
    
    st.subheader("Manufacturing Deviation Analysis")
    
    deviation_input = st.text_area(
        "Describe the manufacturing deviation:",
        placeholder="e.g., Temperature sensor failed during pasteurization, showing 65°C instead of required 72°C",
        height=100
    )
    
    if st.button("Assess Risk", type="primary"):
        if deviation_input.strip():
            assessment = assess_risk(deviation_input)
            
            if assessment:
                st.session_state.risk_assessments.append(assessment)
                
                # Display assessment
                col1, col2 = st.columns([1, 1])
                
                with col1:
                    st.metric("Risk Score", f"{assessment.risk_score:.2f}")
                    st.metric("Risk Level", assessment.risk_level)
                
                with col2:
                    st.metric("Risk Factors", len(assessment.identified_factors))
                    st.metric("Recommendations", len(assessment.recommendations))
                
                # Details
                st.write("**Deviation Description:**")
                st.write(assessment.deviation)
                
                st.write("**Identified Risk Factors:**")
                for factor in assessment.identified_factors:
                    st.write(f"- {factor}")
                
                st.write("**Recommendations:**")
                for i, rec in enumerate(assessment.recommendations, 1):
                    st.write(f"{i}. {rec}")
                
                # Risk visualization
                risk_colors = {
                    "Low": "#28a745",
                    "Medium": "#ffc107",
                    "High": "#fd7e14",
                    "Critical": "#dc3545"
                }
                
                fig = px.bar(
                    x=[assessment.risk_level],
                    y=[assessment.risk_score],
                    color=[assessment.risk_level],
                    color_discrete_map=risk_colors,
                    title="Risk Assessment Result"
                )
                
                st.plotly_chart(fig, use_container_width=True)
    
    # Previous assessments
    if st.session_state.risk_assessments:
        st.subheader("Previous Assessments")
        
        for assessment in st.session_state.risk_assessments[-5:]:
            with st.expander(f"Assessment - {assessment.risk_level} Risk", expanded=False):
                st.write(f"**Timestamp:** {assessment.timestamp}")
                st.write(f"**Risk Score:** {assessment.risk_score:.2f}")
                st.write(f"**Deviation:** {assessment.deviation}")

def main():
    """Main application"""
    # Initialize session state
    init_session_state()
    
    # Page configuration
    st.set_page_config(
        page_title="Manufacturing RAG System - Chroma UI Fixed",
        page_icon="",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS
    st.markdown("""
    <style>
        .main-header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 1rem;
            border-radius: 0.5rem;
            color: white;
            text-align: center;
            margin-bottom: 2rem;
        }
        .status-indicator {
            padding: 0.5rem;
            border-radius: 0.25rem;
            margin: 0.25rem 0;
            font-size: 0.875rem;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Header
    st.markdown('<div class="main-header"><h1> Manufacturing RAG System - Chroma UI Fixed</h1><p>Prominent Process button for easy file processing</p></div>', unsafe_allow_html=True)
    
    # Render sidebar
    render_sidebar()
    
    # Main tabs
    tab1, tab2, tab3, tab4 = st.tabs(["Knowledge Base", "Embedding Status", "Chatbot", "Risk Assessment"])
    
    with tab1:
        render_knowledge_base()
    
    with tab2:
        render_embedding_status()
    
    with tab3:
        render_chatbot()
    
    with tab4:
        render_risk_assessment()

if __name__ == "__main__":
    main()
