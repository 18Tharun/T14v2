# Pinecone Vector Database Integration Guide

## Overview
Pinecone is the vector database used in this system for semantic search and RAG (Retrieval-Augmented Generation) capabilities. It enables fast similarity search over manufacturing documents, SOPs, and regulations.

## Why Pinecone for Manufacturing RAG

### 1. Semantic Search Capabilities
- Natural language understanding of manufacturing terminology
- Context-aware document retrieval
- Similarity-based ranking of relevant documents

### 2. Scalability
- Handles millions of document vectors
- Sub-millisecond query performance
- Automatic scaling based on usage

### 3. Enterprise Features
- Managed service (no infrastructure maintenance)
- Built-in security and compliance
- Multi-region deployment options

## Current Pinecone Integration

### 1. Configuration
```python
# app/rag/pinecone_store.py
from pinecone import Pinecone, ServerlessSpec
import os

class PineconeConfig:
    def __init__(self):
        self.api_key = os.getenv('PINECONE_API_KEY')
        self.index_name = os.getenv('PINECONE_INDEX', 'manufacturing-rag')
        self.host = os.getenv('PINECONE_HOST')  # For existing index
        self.cloud = os.getenv('PINECONE_CLOUD', 'aws')
        self.region = os.getenv('PINECONE_REGION', 'us-west-2')

class PineconeIndexManager:
    def __init__(self, config: PineconeConfig):
        self.config = config
        self.client = Pinecone(api_key=config.api_key)
        self.index = None
    
    def ensure_index(self, dimension: int, metric: str = "cosine"):
        """Create index if it doesn't exist"""
        try:
            if self.config.host:
                # Connect to existing index
                self.index = self.client.Index(self.config.index_name, host=self.config.host)
            else:
                # Create new serverless index
                if self.config.index_name not in self.client.list_indexes().names():
                    self.client.create_index(
                        name=self.config.index_name,
                        dimension=dimension,
                        metric=metric,
                        spec=ServerlessSpec(
                            cloud=self.config.cloud,
                            region=self.config.region
                        )
                    )
                self.index = self.client.Index(self.config.index_name)
            return True
        except Exception as e:
            print(f"Error creating Pinecone index: {e}")
            return False
    
    def get_index(self):
        """Get the index object"""
        if not self.index:
            self.ensure_index(1536)  # Default OpenAI embedding dimension
        return self.index
```

### 2. Document Ingestion
```python
# app/rag/pinecone_store.py (continued)
def to_documents(chunks: list[str], source: str, extra_metadata: dict = None) -> list[Document]:
    """Convert text chunks to LangChain documents with metadata"""
    documents = []
    for i, chunk in enumerate(chunks):
        metadata = {
            "source": source,
            "chunk_id": i,
            "total_chunks": len(chunks)
        }
        if extra_metadata:
            metadata.update(extra_metadata)
        
        documents.append(Document(page_content=chunk, metadata=metadata))
    return documents

class PineconeVectorStore:
    def __init__(self, index_manager, embeddings):
        self.index_manager = index_manager
        self.embeddings = embeddings
        self.index = index_manager.get_index()
    
    def add_documents(self, documents: list[Document], namespace: str = "manufacturing"):
        """Add documents to Pinecone with embeddings"""
        texts = [doc.page_content for doc in documents]
        metadatas = [doc.metadata for doc in documents]
        
        # Generate embeddings
        embeddings = self.embeddings.embed_documents(texts)
        
        # Prepare vectors for Pinecone
        vectors = []
        for i, (text, embedding, metadata) in enumerate(zip(texts, embeddings, metadatas)):
            vectors.append({
                "id": f"{metadata['source']}_chunk_{i}",
                "values": embedding,
                "metadata": {
                    **metadata,
                    "text": text,
                    "namespace": namespace
                }
            })
        
        # Upsert to Pinecone
        self.index.upsert(vectors=vectors, namespace=namespace)
        return len(vectors)
    
    def similarity_search(self, query: str, k: int = 5, namespace: str = "manufacturing", 
                      filter_dict: dict = None) -> list[Document]:
        """Search for similar documents"""
        # Generate query embedding
        query_embedding = self.embeddings.embed_query(query)
        
        # Build filter
        filter_dict = filter_dict or {}
        filter_dict["namespace"] = namespace
        
        # Search Pinecone
        results = self.index.query(
            vector=query_embedding,
            top_k=k,
            include_metadata=True,
            namespace=namespace,
            filter=filter_dict
        )
        
        # Convert to LangChain documents
        documents = []
        for match in results['matches']:
            metadata = match['metadata']
            documents.append(Document(
                page_content=metadata.get('text', ''),
                metadata={
                    k: v for k, v in metadata.items() 
                    if k != 'text'
                }
            ))
        
        return documents
```

### 3. RAG Integration
```python
# app/rag/rag_graph.py
def build_rag_graph(*, llm, retriever, prompts=None):
    """Build RAG workflow with Pinecone integration"""
    
    def retrieve_node(state: RagState) -> Dict[str, Any]:
        """Retrieve relevant documents from Pinecone"""
        q = state["question"]
        docs = retriever.invoke(q)
        return {"retrieved_docs": docs}
    
    def answer_node(state: RagState) -> Dict[str, Any]:
        """Generate answer using retrieved context"""
        docs = state.get("retrieved_docs", [])
        
        # Format context with citations
        context_parts = []
        for i, d in enumerate(docs):
            src = d.metadata.get("source", "?")
            context_parts.append(f"[{i+1}] source={src}\n{d.page_content}")
        context = "\n\n".join(context_parts)
        
        # Generate answer
        msg = prompts.answer_prompt.format_messages(
            question=state["question"], 
            context=context
        )
        resp = llm.invoke(msg)
        return {"answer": getattr(resp, "content", str(resp))}
    
    # Build workflow graph
    g = StateGraph(RagState)
    g.add_node("retrieve", retrieve_node)
    g.add_node("answer", answer_node)
    g.set_entry_point("retrieve")
    g.add_edge("retrieve", "answer")
    g.add_edge("answer", END)
    return g.compile()
```

## Manufacturing Document Namespaces

### 1. Namespace Strategy
```python
# Document organization by namespace
NAMESPACES = {
    "fssai_regulations": "FSSAI compliance regulations and standards",
    "sops": "Standard Operating Procedures for manufacturing",
    "quality_standards": "Quality control standards and specifications", 
    "safety_guidelines": "Safety procedures and guidelines",
    "maintenance_procedures": "Equipment maintenance and calibration",
    "best_practices": "Manufacturing best practices and lessons learned"
}

# Usage in manufacturing dashboard
def ingest_document_with_namespace(uploaded_file, document_type, namespace):
    """Ingest document with appropriate namespace"""
    splitter = build_splitter(chunk_size=900, chunk_overlap=150)
    raw_text = read_pdf_text(uploaded_file.getvalue())
    chunks = splitter.split_text(raw_text)
    
    metadata = {
        "doc_type": document_type,
        "upload_date": datetime.now().isoformat(),
        "uploaded_by": st.session_state.current_user
    }
    
    docs = to_documents(chunks, uploaded_file.name, metadata)
    vectordb.add_documents(docs, namespace=namespace)
```

### 2. Metadata Filtering
```python
# Advanced filtering capabilities
def search_with_filters(query, doc_type=None, year=None, namespace="manufacturing"):
    """Search with metadata filters"""
    filter_dict = {}
    
    if doc_type:
        filter_dict["doc_type"] = {"$eq": doc_type}
    
    if year:
        filter_dict["year"] = {"$eq": year}
    
    search_kwargs = {"k": 10, "namespace": namespace}
    if filter_dict:
        search_kwargs["filter"] = filter_dict
    
    retriever = vectordb.as_retriever(search_kwargs=search_kwargs)
    return retriever.invoke(query)
```

## Environment Configuration

### 1. Pinecone Setup
```bash
# Install Pinecone client
pip install pinecone-client

# Set environment variables
export PINECONE_API_KEY="your-api-key"
export PINECONE_INDEX="manufacturing-rag"
export PINECONE_CLOUD="aws"
export PINECONE_REGION="us-west-2"
```

### 2. Index Creation Script
```python
# scripts/setup_pinecone.py
from pinecone import Pinecone, ServerlessSpec
import os

def setup_manufacturing_index():
    api_key = os.getenv('PINECONE_API_KEY')
    index_name = os.getenv('PINECONE_INDEX', 'manufacturing-rag')
    
    pc = Pinecone(api_key=api_key)
    
    # Check if index exists
    if index_name not in pc.list_indexes().names():
        pc.create_index(
            name=index_name,
            dimension=1536,  # OpenAI text-embedding-3-large
            metric="cosine",
            spec=ServerlessSpec(
                cloud="aws",
                region="us-west-2"
            )
        )
        print(f"Created index: {index_name}")
    else:
        print(f"Index {index_name} already exists")
    
    # Get index stats
    index = pc.Index(index_name)
    stats = index.describe_index_stats()
    print(f"Index stats: {stats}")

if __name__ == "__main__":
    setup_manufacturing_index()
```

## Manufacturing Document Processing

### 1. Document Types Supported
```python
SUPPORTED_DOCUMENT_TYPES = {
    "fssai_regulation": {
        "description": "FSSAI compliance regulations",
        "namespace": "fssai",
        "chunk_size": 800,
        "overlap": 100
    },
    "sop": {
        "description": "Standard Operating Procedures",
        "namespace": "sops", 
        "chunk_size": 900,
        "overlap": 150
    },
    "quality_standard": {
        "description": "Quality control standards",
        "namespace": "quality",
        "chunk_size": 700,
        "overlap": 120
    },
    "safety_guideline": {
        "description": "Safety procedures",
        "namespace": "safety",
        "chunk_size": 600,
        "overlap": 80
    }
}
```

### 2. Manufacturing-Specific Text Processing
```python
def preprocess_manufacturing_text(text: str) -> str:
    """Preprocess text for better embedding quality"""
    import re
    
    # Standardize manufacturing terminology
    terminology_map = {
        "temp": "temperature",
        "psi": "pressure",
        "lbs": "pounds",
        "kg": "kilograms",
        "hrs": "hours",
        "mins": "minutes"
    }
    
    # Apply terminology standardization
    for abbr, full_term in terminology_map.items():
        text = re.sub(r'\b' + abbr + r'\b', full_term, text, flags=re.IGNORECASE)
    
    # Preserve important numbers and units
    text = re.sub(r'(\d+\.?\d*)\s*([a-zA-Z/]+)', r'\1 \2', text)
    
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    return text
```

## Performance Optimization

### 1. Batch Processing
```python
def batch_ingest_documents(documents: list, batch_size: int = 100):
    """Ingest documents in batches for better performance"""
    for i in range(0, len(documents), batch_size):
        batch = documents[i:i + batch_size]
        vectordb.add_documents(batch)
        print(f"Ingested batch {i//batch_size + 1}/{(len(documents)-1)//batch_size + 1}")
```

### 2. Caching Strategy
```python
from functools import lru_cache
import hashlib

class CachedRAGService:
    def __init__(self, rag_graph, cache_size: int = 100):
        self.rag_graph = rag_graph
        self.cache_size = cache_size
    
    @lru_cache(maxsize=100)
    def _get_cache_key(self, query: str) -> str:
        """Generate cache key for query"""
        return hashlib.md5(query.encode()).hexdigest()
    
    async def answer_question(self, question: str) -> dict:
        """Answer question with caching"""
        cache_key = self._get_cache_key(question)
        
        # Check cache first
        if hasattr(self, '_cache') and cache_key in self._cache:
            return self._cache[cache_key]
        
        # Process through RAG
        result = self.rag_graph.invoke({"question": question})
        
        # Cache result
        if not hasattr(self, '_cache'):
            self._cache = {}
        self._cache[cache_key] = result
        
        return result
```

## Monitoring and Analytics

### 1. Pinecone Usage Monitoring
```python
def get_pinecone_stats():
    """Get Pinecone index statistics"""
    index = pinecone_client.Index(index_name)
    stats = index.describe_index_stats()
    
    return {
        "vector_count": stats.get('totalVectorCount', 0),
        "namespaces": stats.get('namespaces', {}),
        "dimension": stats.get('dimension', 0),
        "index_size": stats.get('indexSize', 0)
    }

def monitor_search_performance(query: str, results_count: int, response_time: float):
    """Monitor search performance for optimization"""
    log_entry = {
        "timestamp": datetime.utcnow().isoformat(),
        "query": query,
        "results_count": results_count,
        "response_time_ms": response_time * 1000,
        "query_length": len(query)
    }
    
    # Log to monitoring system
    print(f"Search performance: {log_entry}")
```

### 2. Document Quality Metrics
```python
def analyze_document_quality(documents: list[Document]) -> dict:
    """Analyze quality of ingested documents"""
    total_chunks = len(documents)
    avg_chunk_size = sum(len(doc.page_content) for doc in documents) / total_chunks
    
    return {
        "total_documents": total_chunks,
        "average_chunk_size": avg_chunk_size,
        "metadata_completeness": sum(1 for doc in documents if doc.metadata.get('source')) / total_chunks,
        "namespace_distribution": analyze_namespace_distribution(documents)
    }

def analyze_namespace_distribution(documents: list[Document]) -> dict:
    """Analyze distribution across namespaces"""
    namespaces = {}
    for doc in documents:
        ns = doc.metadata.get('namespace', 'unknown')
        namespaces[ns] = namespaces.get(ns, 0) + 1
    return namespaces
```

## Integration with Manufacturing Workflow

### 1. Real-time Document Updates
```python
def update_sop_document(sop_id: str, updated_content: str):
    """Update SOP document in real-time"""
    # Remove old vectors
    index = pinecone_client.Index(index_name)
    index.delete(filter={"sop_id": sop_id}, namespace="sops")
    
    # Process and re-ingest updated content
    chunks = chunk_document(updated_content)
    documents = to_documents(chunks, f"SOP-{sop_id}", {"sop_id": sop_id, "updated": datetime.now()})
    vectordb.add_documents(documents, namespace="sops")
    
    # Notify manufacturing systems
    notify_sop_update(sop_id)
```

### 2. Compliance Checking Integration
```python
async def check_compliance_for_deviation(deviation_data: dict) -> dict:
    """Check compliance requirements for a deviation"""
    # Build compliance query
    query = f"""
    Compliance requirements for {deviation_data['type']} deviations 
    affecting {deviation_data['parameter_affected']} in {deviation_data['plant_line']}
    """
    
    # Search relevant regulations and SOPs
    compliance_results = await rag_service.search_compliance(query)
    
    return {
        "applicable_regulations": compliance_results.get('regulations', []),
        "required_approvals": compliance_results.get('approvals', []),
        "risk_factors": compliance_results.get('risks', []),
        "mitigation_requirements": compliance_results.get('mitigations', [])
    }
```

## Security and Access Control

### 1. Namespace-Based Access Control
```python
def check_namespace_access(user_role: str, namespace: str) -> bool:
    """Check if user role can access namespace"""
    access_matrix = {
        "Production Supervisor": ["sops", "quality", "safety"],
        "Quality Head": ["fssai", "sops", "quality", "safety"],
        "Plant Manager": ["fssai", "sops", "quality", "safety", "maintenance"],
        "Engineering Lead": ["sops", "maintenance", "quality"],
        "Compliance Officer": ["fssai", "sops", "quality", "safety", "best_practices"]
    }
    
    return namespace in access_matrix.get(user_role, [])
```

### 2. Data Encryption
```python
# Encrypt sensitive metadata before storing
def encrypt_sensitive_metadata(metadata: dict) -> dict:
    """Encrypt sensitive information in metadata"""
    sensitive_fields = ["employee_id", "contact_info", "internal_codes"]
    
    encrypted_metadata = metadata.copy()
    for field in sensitive_fields:
        if field in metadata:
            encrypted_metadata[field] = encrypt_value(metadata[field])
    
    return encrypted_metadata
```

This Pinecone integration provides a robust foundation for manufacturing document search and RAG capabilities with enterprise-grade security and performance.
