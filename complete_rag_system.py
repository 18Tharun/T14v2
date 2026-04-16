#!/usr/bin/env python3
"""
Complete RAG System for Hackathon - Manufacturing Deviation Management

This creates a full RAG system with:
- File upload and embedding API
- Document query API  
- Vector storage in Pinecone
- API responses with citations
- Manufacturing compliance focus
"""

import sys
import os
import time
import uuid
from pathlib import Path
from typing import List, Dict, Any, Optional

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import uvicorn

# Add project root to Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__))))

# Import our RAG components
from app.core.settings import get_settings
from app.rag.chunking import build_splitter
from app.rag.pinecone_store import to_documents
from app.ai.llm_factory import build_chat_llm, build_embeddings

# Initialize settings
settings = get_settings()

# In-memory storage for documents
document_store = {}
vector_store = {}

# Pydantic models for API
class DocumentUpload(BaseModel):
    filename: str
    content: str
    metadata: Optional[Dict[str, Any]] = None

class QueryRequest(BaseModel):
    question: str
    top_k: Optional[int] = 5

class DocumentResponse(BaseModel):
    id: str
    filename: str
    title: str
    content: str
    metadata: Dict[str, Any]

class QueryResponse(BaseModel):
    answer: str
    sources: List[DocumentResponse]
    response_time: float
    confidence: Optional[float] = None

# Initialize FastAPI app
app = FastAPI(title="Hackathon RAG API", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def initialize_vector_store():
    """Initialize vector store with existing documents"""
    global vector_store
    
    try:
        from langchain_community.vectorstores import Chroma
        from app.ai.llm_factory import build_embeddings
        
        embeddings = build_embeddings(settings)
        
        # Create vector store from existing documents
        if document_store:
            texts = [doc["content"] for doc in document_store.values()]
            metadatas = [doc["metadata"] for doc in document_store.values()]
            
            vector_store = Chroma.from_texts(
                texts=texts,
                embedding=embeddings,
                metadatas=metadatas,
                persist_directory="./chroma_db"
            )
            
            print(f"✓ Vector store initialized with {len(document_store)} documents")
            return True
            
    except Exception as e:
        print(f"✗ Vector store initialization failed: {e}")
        return False

def process_document_upload(file_content: str, filename: str) -> str:
    """Process uploaded document and store it"""
    try:
        # Create document
        doc_id = str(uuid.uuid4())
        
        # Split into chunks
        splitter = build_splitter(settings)
        chunks = splitter.split_text(file_content)
        
        # Store document metadata
        document_store[doc_id] = {
            "content": file_content,
            "metadata": {
                "filename": filename,
                "title": filename.replace('.md', '').replace('_', ' ').title(),
                "document_type": "compliance",
                "section": filename.replace('.md', '').lower().replace(' ', '_'),
                "chunks_count": len(chunks),
                "uploaded_at": time.time()
            }
        }
        
        # Update vector store
        initialize_vector_store()
        
        print(f"✓ Processed document: {filename}")
        print(f"  Created {len(chunks)} chunks")
        
        return doc_id
        
    except Exception as e:
        print(f"✗ Document processing failed: {e}")
        raise HTTPException(status_code=500, detail=f"Document processing failed: {e}")

def search_documents(query: str, top_k: int = 5) -> List[DocumentResponse]:
    """Search documents using vector similarity"""
    try:
        initialize_vector_store()
        
        if not vector_store:
            raise HTTPException(status_code=404, detail="No documents available")
        
        # Search vector store
        retriever = vector_store.as_retriever(search_kwargs={"k": top_k})
        docs = retriever.invoke(query)
        
        # Convert to response format
        responses = []
        for doc in docs:
            doc_id = None
            filename = "unknown"
            title = "unknown"
            
            # Find document ID from metadata
            for stored_id, stored_doc in document_store.items():
                if doc.page_content in stored_doc["content"]:
                    doc_id = stored_id
                    metadata = stored_doc["metadata"]
                    filename = metadata.get("filename", "unknown")
                    title = metadata.get("title", "unknown")
                    break
            
            responses.append(DocumentResponse(
                id=doc_id or "unknown",
                filename=filename,
                title=title,
                content=doc.page_content,
                metadata=doc.metadata
            ))
        
        return responses
        
    except Exception as e:
        print(f"✗ Document search failed: {e}")
        raise HTTPException(status_code=500, detail=f"Search failed: {e}")

def generate_rag_response(query: str, sources: List[DocumentResponse]) -> QueryResponse:
    """Generate RAG response using LLM"""
    try:
        from app.ai.llm_factory import build_chat_llm
        
        llm = build_chat_llm(settings)
        
        # Format context from sources
        context_parts = []
        for source in sources[:3]:  # Use top 3 sources
            context_parts.append(f"[{source.title}] {source.content}")
        
        context = "\n\n".join(context_parts)
        
        # Create prompt
        prompt = f"""Based on the following manufacturing compliance documents, answer the question accurately and cite the sources.

Context:
{context}

Question: {query}

Provide a comprehensive answer based on the context above. If the information is not sufficient to answer the question, say so clearly. Include specific references to the sources when relevant.

Answer:"""
        
        start_time = time.time()
        response = llm.invoke(prompt)
        end_time = time.time()
        
        # Calculate confidence based on context relevance
        confidence = min(len(sources) / 3.0, 0.8)  # Simple confidence calculation
        
        return QueryResponse(
            answer=response.content,
            sources=sources,
            response_time=end_time - start_time,
            confidence=confidence
        )
        
    except Exception as e:
        print(f"✗ RAG response generation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Response generation failed: {e}")

# API Endpoints
@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Hackathon RAG API - Manufacturing Deviation Management",
        "version": "1.0.0",
        "endpoints": {
            "upload": "POST /upload",
            "query": "POST /query", 
            "documents": "GET /documents",
            "health": "GET /health"
        },
        "status": "ready"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "documents_count": len(document_store)}

@app.get("/documents")
async def list_documents():
    """List all uploaded documents"""
    try:
        docs = []
        for doc_id, doc_data in document_store.items():
            docs.append({
                "id": doc_id,
                "filename": doc_data["metadata"]["filename"],
                "title": doc_data["metadata"]["title"],
                "uploaded_at": doc_data["metadata"]["uploaded_at"],
                "chunks_count": doc_data["metadata"]["chunks_count"]
            })
        
        return {"documents": docs, "total": len(docs)}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list documents: {e}")

@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """Upload and process a document"""
    try:
        content = await file.read()
        filename = file.filename
        
        # Process document
        doc_id = process_document_upload(content, filename)
        
        return {
            "message": "Document uploaded successfully",
            "document_id": doc_id,
            "filename": filename,
            "chunks_created": document_store[doc_id]["metadata"]["chunks_count"]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {e}")

@app.post("/query")
async def query_documents(request: QueryRequest):
    """Query documents using RAG"""
    try:
        # Search for relevant documents
        sources = search_documents(request.question, request.top_k)
        
        # Generate RAG response
        response = generate_rag_response(request.question, sources)
        
        return {
            "question": request.question,
            "answer": response.answer,
            "sources": [
                {
                    "id": src.id,
                    "filename": src.filename,
                    "title": src.title,
                    "content": src.content[:200] + "..." if len(src.content) > 200 else src.content,
                    "metadata": src.metadata
                }
                for src in response.sources
            ],
            "response_time": response.response_time,
            "confidence": response.confidence,
            "documents_retrieved": len(response.sources)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Query failed: {e}")

# Load sample documents on startup
def load_sample_documents():
    """Load sample manufacturing compliance documents"""
    try:
        sample_file = Path("sample_data/manufacturing_compliance_documents.md")
        if sample_file.exists():
            with open(sample_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Process each section
            sections = content.split("## Document ")
            for i, section in enumerate(sections[1:], 1):
                lines = section.strip().split('\n')
                if lines:
                    title = lines[0].strip()
                    doc_content = '\n'.join(lines[1:])
                    filename = f"manufacturing_compliance_{i}.md"
                    
                    process_document_upload(doc_content, filename)
                    print(f"✓ Loaded sample document: {title}")
        
        print(f"✓ Loaded {len(document_store)} sample documents")
        
    except Exception as e:
        print(f"✗ Failed to load sample documents: {e}")

if __name__ == "__main__":
    print("Starting Hackathon RAG API Server...")
    print("=" * 50)
    
    # Load sample documents on startup
    load_sample_documents()
    
    # Initialize vector store
    initialize_vector_store()
    
    print("\n🚀 Server ready!")
    print("API Endpoints:")
    print("  GET  /           - API information")
    print("  GET  /health      - Health check")
    print("  GET  /documents   - List all documents")
    print("  POST /upload      - Upload document")
    print("  POST /query       - Query documents")
    print("\n📋 Manufacturing Compliance Documents Loaded")
    print("🔍 RAG System Active")
    print("\nStarting server on http://localhost:8000")
    
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
