# RAG Testing Guide - Manufacturing Deviation Management

## RAG Architecture Overview

### How RAG Works in Our System

```
User Query -> RAG Graph -> Pinecone Vector Search -> LLM -> Response with Citations
```

**Components:**
1. **Vector Store (Pinecone)**: Stores document embeddings
2. **Retriever**: Finds relevant documents based on semantic similarity
3. **LangGraph**: Orchestrates the RAG workflow
4. **LLM**: Generates answers using retrieved context

### API Structure

**No REST APIs** - We use direct function calls within the Streamlit app:

```python
# RAG Processing Flow
ai_manager.process_request("compliance_query", {"question": "your question"})
    -> ai_manager._process_rag_request()
        -> rag_graph.invoke({"question": question})
            -> retrieve_node() -> pinecone similarity search
            -> answer_node() -> LLM with context
```

## Testing Methods

### 1. Streamlit UI Testing (Recommended)

**Steps:**
1. Run: `streamlit run app/enhanced_streamlit_app.py`
2. Go to "RAG Assistant" tab
3. Ask questions about manufacturing compliance
4. Check responses and sources

### 2. Programmatic Testing

```python
from app.ai.ai_manager import get_ai_manager
from app.rag.pinecone_store import build_pinecone_store

# Initialize
ai_manager = get_ai_manager()
ai_manager.initialize()

# Test query
result = ai_manager.process_request(
    "compliance_query", 
    {"question": "What are the temperature requirements for pasteurization?"}
)

print(f"Success: {result.success}")
print(f"Answer: {result.data.get('answer')}")
print(f"Sources: {result.data.get('sources')}")
print(f"Confidence: {result.confidence}")
```

### 3. Direct RAG Graph Testing

```python
from app.rag.rag_graph import build_rag_graph
from app.rag.pinecone_store import build_retriever

# Build components
retriever = build_retriever(vector_store, top_k=5)
rag_graph = build_rag_graph(llm=self.llm, retriever=retriever)

# Test directly
result = rag_graph.invoke({"question": "your question"})
print(result)
```

## Configuration Details

### Current RAG Configuration
```python
# From app/core/settings.py
rag_namespace: str = "fssai"          # Pinecone namespace
rag_top_k: int = 5                    # Documents to retrieve
rag_chunk_size: int = 900             # Text chunk size
rag_chunk_overlap: int = 150          # Overlap between chunks
```

### Pinecone Setup
```python
# From app/rag/pinecone_store.py
class PineconeConfig:
    api_key: str
    index: str
    namespace: str
    cloud: str = "aws"
    region: str = "us-east-1"
```

## Testing Checklist

### Basic Functionality Tests
- [ ] Simple factual questions return answers
- [ ] Complex questions get relevant context
- [ ] Sources are properly cited
- [ ] No answers when no relevant documents found
- [ ] Error handling for malformed queries

### Performance Tests
- [ ] Response time < 5 seconds
- [ ] Confidence scores > 0.7 for relevant queries
- [ ] Retrieved documents are actually relevant

### Integration Tests
- [ ] Works with manufacturing deviation context
- [ ] Handles FSSAI regulation queries
- [ ] Processes SOP questions correctly

## Sample Test Queries

### Manufacturing Compliance Questions
1. "What are the temperature requirements for food pasteurization?"
2. "What is the maximum allowed deviation for pH levels?"
3. "How often should equipment be calibrated?"
4. "What are the documentation requirements for critical control points?"
5. "What is the procedure for handling batch failures?"

### Risk Assessment Questions
1. "What are the critical factors in HACCP implementation?"
2. "How do you assess microbial contamination risks?"
3. "What are the validation requirements for new processes?"
4. "What are the recall procedures for contaminated products?"

## Troubleshooting

### Common Issues

1. **No Results Found**
   - Check Pinecone connection
   - Verify namespace exists
   - Ensure documents are indexed

2. **Poor Quality Answers**
   - Check chunk size (try 500-1500)
   - Adjust top_k (try 3-10)
   - Verify prompt template

3. **Slow Response**
   - Check Pinecone region settings
   - Reduce top_k value
   - Optimize chunk overlap

4. **Connection Errors**
   - Verify API keys in .env
   - Check Pinecone index exists
   - Test internet connectivity

### Debug Commands

```python
# Check Pinecone connection
from app.rag.pinecone_store import build_pinecone_store
store = build_pinecone_store(settings)
print(f"Index stats: {store.index.describe_index_stats()}")

# Test embeddings
from app.ai.llm_factory import build_embeddings
embeddings = build_embeddings(settings)
test_embedding = embeddings.embed_query("test query")
print(f"Embedding dimension: {len(test_embedding)}")

# Check retriever
retriever = build_retriever(store, settings.rag_top_k)
docs = retriever.invoke("temperature requirements")
print(f"Retrieved {len(docs)} documents")
```

## Performance Monitoring

### Metrics to Track
- Response time per query
- Number of documents retrieved
- Confidence scores
- User satisfaction (if applicable)

### Optimization Tips
1. **Chunk Size**: 500-1500 characters works well for technical documents
2. **Top K**: 3-7 documents balance quality vs. speed
3. **Overlap**: 10-20% of chunk size prevents context loss
4. **Namespace**: Separate corpora by domain (fssai, sop, internal)

## Next Steps

1. **Load Sample Data**: Use the provided manufacturing documents
2. **Index Documents**: Run the ingestion process
3. **Test Queries**: Use the sample questions above
4. **Validate Results**: Check answer quality and citations
5. **Iterate**: Adjust configuration based on results
