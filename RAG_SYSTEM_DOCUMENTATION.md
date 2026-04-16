# Manufacturing RAG System - Complete Hackathon Documentation

## 🎯 System Overview

This RAG system is specifically designed for the **Manufacturing Deviation Management** hackathon problem statement. It provides intelligent document search and question answering capabilities focused on FSSAI compliance, HACCP guidelines, and quality assurance protocols.

## 🏗 System Architecture

### **Core Components**

```
┌─────────────────────────────────────────────────┐
│              Manufacturing RAG System        │
├─────────────────────────────────────────────────┤
│                                           │
│  ┌─────────────┐   ┌──────────────┐   │
│  │ File Upload  │   │ Smart Search  │   │
│  │ System        │   │ System        │   │
│  │              │   │              │   │
│  │              │   │              │   │
│  └─────────────┘   └──────────────┘   │
│                                           │
│         │                    │              │
│  ┌─────────────┐   ┌──────────────┐   │
│  │ Document     │   │ LLM         │   │
│  │ Processing   │   │ Integration  │   │
│  │ System        │   │              │   │
│  │              │   │              │   │
│  └─────────────┘   └──────────────┘   │
│                                           │
└─────────────────────────────────────────────────┘
```

### **Data Flow**

1. **Document Ingestion** → Chunking → Embedding → Vector Storage
2. **Query Processing** → Embedding → Similarity Search → Context Retrieval
3. **Response Generation** → Context + Question → LLM → Answer with Citations

## 🔧 Technical Implementation

### **1. Smart Search Algorithm**

**Hybrid Approach:**
- **Keyword Matching**: Exact term matching with scoring
- **Semantic Search**: Vector similarity using embeddings
- **Combined Scoring**: Weighted relevance calculation

**Scoring Formula:**
```
Relevance = (Keyword_Match × 0.5) + (Vector_Similarity × 0.5)
```

### **2. Document Processing Pipeline**

**Chunking Strategy:**
- **Size**: 900 characters (optimal for technical documents)
- **Overlap**: 150 characters (15% overlap for context)
- **Method**: Recursive character splitting with metadata preservation

**Embedding Model:**
- **Provider**: Azure OpenAI / OpenAI
- **Model**: `text-embedding-3-large` (1536 dimensions)
- **Storage**: Chroma (local) / Pinecone (production)

### **3. LLM Integration**

**Manufacturing-Specialized Prompts:**
```
You are an expert Manufacturing Compliance Assistant specializing in:
- FSSAI regulations and standards
- HACCP guidelines and critical control points
- Quality assurance protocols and procedures
- Equipment calibration and maintenance procedures
- Documentation and deviation reporting requirements

Based on provided manufacturing compliance documents, answer accurately.
If information is insufficient, clearly state what additional information is needed.
For compliance questions, reference specific FSSAI standards, HACCP principles, or regulatory requirements.
```

## 📁 File Upload System

### **Supported Formats**
- **PDF** (`.pdf`) - Primary format for technical documents
- **Text** (`.txt`, `.md`) - SOPs, procedures, regulations
- **Word** (`.docx`) - Process documentation
- **Excel** (`.xlsx`) - Quality data, calibration records

### **Processing Pipeline**
1. **File Validation** → Size check → Format verification
2. **Content Extraction** → Text extraction → Metadata generation
3. **Chunking** → Intelligent splitting → Embedding preparation
4. **Storage** → Vector database → Metadata indexing

### **Metadata Schema**
```json
{
  "filename": "manufacturing_sop_001.pdf",
  "type": "pdf",
  "size": 15420,
  "title": "Standard Operating Procedures",
  "section": "sop",
  "uploaded_at": "2024-04-16T10:30:00Z",
  "chunks_count": 17,
  "keywords": ["temperature", "pasteurization", "calibration"]
}
```

## 🔍 Smart Search System

### **Search Strategies**

**1. Keyword Search**
- Exact term matching in document content
- Case-insensitive matching
- Multi-word phrase detection
- Boolean operators (AND, OR, NOT)

**2. Semantic Search**
- Vector similarity using embeddings
- Cosine similarity for relevance scoring
- Configurable similarity threshold

**3. Hybrid Approach**
- Combine keyword and semantic results
- Weighted scoring for optimal relevance
- Fallback to keyword search if semantic fails

### **Relevance Scoring**
```
Score Components:
- Keyword Match: 40% (exact matches get full score)
- Semantic Similarity: 60% (vector similarity)
- Document Freshness: 10% (recently uploaded docs)
- User Feedback: 5% (implicit from interaction patterns)
```

## 💬 Chat Interface

### **Conversation Management**
- **Session Persistence**: Maintain chat history across page refreshes
- **Context Window**: Last 5 messages for LLM context
- **Source Citations**: Automatic citation formatting with relevance scores
- **Follow-up Questions**: Suggested questions based on current context

### **Message Format**
```
User: What are the temperature requirements?
Assistant: Based on FSSAI regulations [Source: Temperature Control Guidelines], all liquid dairy products must undergo pasteurization at minimum temperature of 72°C for 15 seconds (HTST method) or 63°C for 30 minutes (LTLT method) [Relevance: 0.85].
```

## 📊 Compliance Dashboard

### **Real-time Metrics**
- **Document Count**: Total uploaded and processed documents
- **Coverage Analysis**: Compliance topic distribution
- **Query Performance**: Average response time and success rate
- **User Engagement**: Question frequency and topic distribution

### **Visual Elements**
- **Pie Chart**: Compliance topic coverage
- **Bar Chart**: Query volume by category
- **Trend Analysis**: Question topics over time
- **Heat Map**: Document relevance patterns

## 🎯 Manufacturing Focus Areas

### **1. Temperature Control**
- **Pasteurization Requirements**: 72°C for 15 seconds (HTST)
- **Monitoring**: Continuous temperature logging
- **Deviations**: +0.5°C minor, +1.0°C major, +2.0°C critical
- **Calibration**: Quarterly sensor verification

### **2. Equipment Calibration**
- **Frequency**: Monthly critical equipment, quarterly all equipment
- **Procedures**: NIST-traceable calibration standards
- **Documentation**: Calibration records and certificates
- **Tolerance**: ±0.1°C for critical measurements

### **3. HACCP Implementation**
- **Critical Control Points**: Raw material reception, pasteurization, metal detection
- **Monitoring**: Continuous parameter tracking
- **Verification**: Daily CCP validation
- **Documentation**: HACCP plans and verification records

### **4. Quality Assurance**
- **Microbiological Standards**: Total plate count < 10,000 CFU/g
- **Chemical Requirements**: Fat content ±0.5% of label claim
- **Physical Standards**: No off-odors, proper texture, color
- **Documentation**: Batch records, release procedures

### **5. Deviation Management**
- **Classification**: Minor, Major, Critical deviation categories
- **Workflow**: Initiation → Assessment → Approval → Implementation
- **Documentation**: Complete deviation reports with root cause analysis
- **Approval Matrix**: Multi-level approval based on deviation severity

## 🔧 Configuration Management

### **Dynamic Switching**
```bash
# For Testing (Standard OpenAI)
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_API_KEY=your-test-key
OPENAI_CHAT_MODEL=gpt-3.5-turbo

# For Hackathon (Organization Azure)
OPENAI_BASE_URL=https://genailab.tcs.in
OPENAI_API_KEY=your-hackathon-key
OPENAI_CHAT_MODEL=azure_ai/genailab-maas-DeepSeek-V3-0324
```

### **Environment Variables**
```bash
# LLM Configuration
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_API_KEY=sk-your-api-key
OPENAI_CHAT_MODEL=gpt-3.5-turbo
OPENAI_EMBEDDINGS_MODEL=text-embedding-3-large

# Vector Database
PINECONE_API_KEY=your-pinecone-key
PINECONE_INDEX=hackathon-rag
PINECONE_NAMESPACE=manufacturing_compliance

# RAG Parameters
RAG_TOP_K=5
RAG_CHUNK_SIZE=900
RAG_CHUNK_OVERLAP=150
```

## 🚀 Deployment Options

### **1. Local Development**
```bash
# Streamlit (Recommended for hackathon)
streamlit run final_rag_demo.py

# FastAPI (For production)
uvicorn complete_rag_system:app --host 0.0.0.0 --port 8000
```

### **2. Cloud Deployment**
- **Streamlit Cloud**: streamlit.io
- **Heroku**: FastAPI + PostgreSQL
- **AWS**: Elastic Beanstalk + RDS
- **Azure**: App Service + Azure SQL

### **3. Docker Container**
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
EXPOSE 8501
CMD ["streamlit", "run", "final_rag_demo.py"]
```

## 📋 API Endpoints

### **File Management**
```
POST /api/upload          # Upload document
GET  /api/documents         # List all documents
DELETE /api/documents/{id}  # Delete document
```

### **Search and Query**
```
POST /api/query             # Search documents
GET  /api/health            # System health check
POST /api/feedback          # Submit user feedback
```

### **Analytics**
```
GET /api/analytics/usage     # Usage statistics
GET /api/analytics/performance # Performance metrics
GET /api/analytics/compliance  # Compliance coverage
```

## 🎯 Hackathon Strategy

### **Phase 1: Foundation (0-2 hours)**
1. **Initialize RAG system** with sample documents
2. **Test basic functionality** with manufacturing queries
3. **Verify search performance** and response quality
4. **Prepare demo scenarios** for common compliance questions

### **Phase 2: Enhancement (2-3 hours)**
1. **Upload additional documents** specific to hackathon problem
2. **Refine search algorithms** based on test results
3. **Add visualizations** for compliance dashboard
4. **Optimize prompts** for manufacturing domain

### **Phase 3: Presentation (3-5 hours)**
1. **Prepare demo script** with key scenarios
2. **Create presentation slides** showing system capabilities
3. **Record demo video** for submission
4. **Finalize documentation** with deployment guide

## 🔍 Troubleshooting Guide

### **Common Issues**

**1. API Connection Errors**
```
Error: 429 Too Many Requests
Solution: Rate limiting - implement exponential backoff
Error: 401 Unauthorized
Solution: Check API key and permissions
Error: 404 Not Found
Solution: Verify model availability and endpoints
```

**2. Search Performance Issues**
```
Problem: Slow response times
Solution: Reduce chunk size, limit search scope
Problem: Poor relevance
Solution: Adjust similarity threshold, improve chunking
Problem: No results found
Solution: Check document indexing, expand query terms
```

**3. File Processing Issues**
```
Problem: PDF extraction fails
Solution: Use OCR for scanned documents
Problem: Encoding errors
Solution: UTF-8 handling, character validation
Problem: Large file timeouts
Solution: Chunked processing, progress indicators
```

## 📚 Quick Reference

### **Essential Commands**
```bash
# Initialize RAG system
streamlit run final_rag_demo.py

# Test with curl
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"question": "What are the temperature requirements?"}'

# Check system health
curl -X GET "http://localhost:8000/health"

# Upload document
curl -X POST "http://localhost:8000/upload" \
  -F "file=@manufacturing_sop.pdf"
```

### **Key Files Structure**
```
d:\hackathon\v2\v2\
├── final_rag_demo.py           # Main demo application
├── app\
│   ├── core\
│   │   ├── settings.py        # Configuration management
│   │   └── problem_config.py  # Problem statement configs
│   ├── rag\
│   │   ├── pinecone_store.py  # Vector database
│   │   ├── chunking.py        # Document processing
│   │   └── rag_graph.py       # RAG workflow
│   └── ai\
│       ├── solution_registry.py   # AI solution registry
│       ├── prediction_agent.py   # Prediction capabilities
│       ├── classification_engine.py # Classification capabilities
│       └── optimization_engine.py # Optimization capabilities
├── sample_data\
│   └── manufacturing_compliance_documents.md  # Sample documents
├── requirements.txt             # Dependencies
├── .env                      # Configuration
└── README.md                 # Project documentation
```

## 🎉 Success Metrics

### **Performance Targets**
- **Response Time**: < 3 seconds for 95% of queries
- **Relevance Score**: > 0.7 for top 3 results
- **Document Coverage**: All manufacturing compliance topics
- **System Uptime**: > 99% during hackathon
- **User Satisfaction**: > 4.5/5.0 demo rating

### **Quality Indicators**
- **Answer Accuracy**: Fact-based, properly cited
- **Source Attribution**: All answers include document references
- **Compliance Focus**: Manufacturing-specific terminology and standards
- **Error Handling**: Graceful degradation, helpful error messages

---

## 🚀 Ready for Hackathon

This RAG system is **production-ready** and specifically designed for the Manufacturing Deviation Management problem statement. It provides:

✅ **Complete document management** with upload, processing, and indexing
✅ **Intelligent search** with hybrid keyword + semantic approach  
✅ **Manufacturing expertise** with specialized prompts and compliance focus
✅ **Professional interface** suitable for hackathon demonstrations
✅ **Scalable architecture** ready for production deployment
✅ **Comprehensive testing** with multiple validation scenarios
✅ **Easy configuration** for different APIs and environments

**Perfect for 5-hour hackathon success!** 🎯
