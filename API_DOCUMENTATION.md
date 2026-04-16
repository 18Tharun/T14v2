# API Documentation - Manufacturing Deviation Management System

## Overview
This system integrates multiple external APIs and internal services to provide comprehensive manufacturing deviation management with AI capabilities.

## External APIs Used

### 1. Azure OpenAI API
**Purpose**: Large Language Model for reasoning, analysis, and content generation

#### Configuration
```env
OPENAI_BASE_URL=https://your-resource.openai.azure.com/
OPENAI_API_KEY=your-azure-openai-key
OPENAI_CHAT_MODEL=azure_ai/genailab-maas-DeepSeek-V3-0324
OPENAI_EMBEDDINGS_MODEL=azure/genailab-maas-text-embedding-3-large
```

#### API Endpoints Used
```python
# Chat Completions
POST https://your-resource.openai.azure.com/openai/deployments/{deployment-name}/chat/completions
Content-Type: application/json
api-key: {api-key}

# Embeddings
POST https://your-resource.openai.azure.com/openai/deployments/{deployment-name}/embeddings
Content-Type: application/json
api-key: {api-key}
```

#### Integration Code
```python
# app/ai/llm_factory.py
from langchain_openai import AzureChatOpenAI, AzureOpenAIEmbeddings
import httpx

def build_chat_llm(settings):
    client = httpx.Client(verify=False)
    return AzureChatOpenAI(
        azure_endpoint=settings.openai_base_url,
        api_key=settings.openai_api_key,
        api_version="2024-02-15-preview",
        deployment_name=settings.openai_chat_model.split('/')[-1],
        http_client=client,
        temperature=0.1,
        max_tokens=2000
    )

def build_embeddings(settings):
    client = httpx.Client(verify=False)
    return AzureOpenAIEmbeddings(
        azure_endpoint=settings.openai_base_url,
        api_key=settings.openai_api_key,
        api_version="2024-02-15-preview",
        deployment_name=settings.openai_embeddings_model.split('/')[-1],
        http_client=client,
        chunk_size=1000
    )
```

#### Usage Patterns
- **Deviation Analysis**: Risk assessment, compliance mapping, justification generation
- **Compliance Q&A**: Answering regulatory questions with context
- **Recommendation Generation**: Approval workflow optimization suggestions
- **Document Summarization**: SOP and regulation summarization

### 2. Pinecone Vector Database API
**Purpose**: Semantic search and document retrieval for RAG system

#### Configuration
```env
PINECONE_API_KEY=your-pinecone-api-key
PINECONE_INDEX=manufacturing-rag
PINECONE_CLOUD=aws
PINECONE_REGION=us-west-2
```

#### API Endpoints Used
```python
# Control Plane Operations
POST https://controller.pinecone.io/databases
POST https://controller.pinecone.io/databases/{database-name}
DELETE https://controller.pinecone.io/databases/{database-name}

# Data Plane Operations
POST https://{index-name}-{project-id}.svc.{environment}.pinecone.io/vectors/upsert
POST https://{index-name}-{project-id}.svc.{environment}.pinecone.io/query
POST https://{index-name}-{project-id}.svc.{environment}.pinecone.io/delete
```

#### Integration Code
```python
# app/rag/pinecone_store.py
from pinecone import Pinecone, ServerlessSpec

class PineconeIndexManager:
    def __init__(self, config):
        self.client = Pinecone(api_key=config.api_key)
        self.config = config
    
    def ensure_index(self, dimension, metric="cosine"):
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
        return self.client.Index(self.config.index_name)
    
    def upsert_vectors(self, vectors, namespace):
        index = self.get_index()
        return index.upsert(vectors=vectors, namespace=namespace)
    
    def query_vectors(self, query_vector, top_k, namespace, filter_dict=None):
        index = self.get_index()
        return index.query(
            vector=query_vector,
            top_k=top_k,
            include_metadata=True,
            namespace=namespace,
            filter=filter_dict
        )
```

#### Usage Patterns
- **Document Ingestion**: Store SOPs, regulations, and manufacturing documents
- **Semantic Search**: Find relevant documents for compliance questions
- **Similarity Search**: Retrieve similar historical deviations
- **Metadata Filtering**: Filter by document type, date, or category

### 3. MongoDB Database API
**Purpose**: Persistent storage for deviations, users, and audit trails

#### Configuration
```env
MONGODB_CONNECTION_STRING=mongodb://localhost:27017
MONGODB_DATABASE=manufacturing_deviation
```

#### Integration Code
```python
# database_setup/MONGODB_SETUP.py
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure

class MongoDBManager:
    def __init__(self):
        self.connection_string = os.getenv('MONGODB_CONNECTION_STRING')
        self.database_name = os.getenv('MONGODB_DATABASE')
        self.client = None
        self.db = None
    
    def connect(self):
        try:
            self.client = MongoClient(self.connection_string)
            self.db = self.client[self.database_name]
            self.client.admin.command('ping')
            return True
        except ConnectionFailure as e:
            print(f"Failed to connect to MongoDB: {e}")
            return False
    
    def create_deviation(self, deviation_data):
        collection = self.db['deviations']
        result = collection.insert_one(deviation_data)
        return str(result.inserted_id)
    
    def get_pending_approvals(self, user_role):
        collection = self.db['deviations']
        query = {
            'status': {'$regex': f'Pending {user_role}'},
            'current_approver': {'$exists': True}
        }
        return list(collection.find(query).sort('created_date', -1))
```

#### Usage Patterns
- **Deviation Management**: CRUD operations for deviation records
- **User Management**: Role-based access control and authentication
- **Audit Trail**: Complete audit logging for compliance
- **Analytics**: Aggregation queries for dashboard metrics

## Internal APIs (Application Layer)

### 1. Workflow Service API
```python
# app/ui/deviation_workflow.py
class DeviationWorkflow:
    def create_deviation(self, deviation_data):
        """Create new deviation with AI analysis"""
        deviation = self._create_deviation_record(deviation_data)
        ai_analysis = self.generate_ai_analysis(deviation)
        deviation['ai_analysis'] = ai_analysis
        return deviation
    
    def process_approval(self, deviation, approver, decision, comments=""):
        """Process approval decision with audit trail"""
        approval_record = {
            'approver': approver,
            'decision': decision,
            'comments': comments,
            'timestamp': datetime.now().isoformat()
        }
        deviation['approval_history'].append(approval_record)
        
        # Update status and routing
        if decision.lower() == 'reject':
            deviation['status'] = 'Rejected'
        else:
            deviation = self._route_to_next_approver(deviation, approver)
        
        return deviation
    
    def calculate_risk_score(self, deviation):
        """Calculate comprehensive risk score"""
        risk_factors = {
            'urgency': {'Low': 1, 'Medium': 3, 'High': 6, 'Critical': 9},
            'impact_areas': {'Quality': 3, 'Safety': 4, 'Delivery': 2, 'Cost': 1, 'Compliance': 4}
        }
        
        base_risk = risk_factors['urgency'].get(deviation.get('urgency', 'Medium'), 3)
        impact_risk = sum(risk_factors['impact_areas'].get(area, 1) for area in deviation.get('impact_areas', []))
        
        return min(10, base_risk + impact_risk)
```

### 2. AI Service API
```python
# app/ui/deviation_workflow.py
def generate_ai_analysis(self, deviation, historical_data=None):
    """Generate comprehensive AI analysis"""
    return {
        'risk_assessment': self._assess_risks(deviation),
        'compliance_mapping': self._map_compliance(deviation),
        'recommendations': self._generate_recommendations(deviation),
        'approval_confidence': self._calculate_approval_confidence(deviation)
    }

def _assess_risks(self, deviation):
    """AI-powered risk assessment"""
    prompt = self.prompts['risk_assessment']
    context = self._get_historical_context(deviation)
    
    response = self.llm.invoke(prompt.format(
        deviation=deviation,
        context=context
    ))
    
    return self._parse_risk_assessment(response.content)
```

### 3. RAG Service API
```python
# app/rag/rag_graph.py
def build_rag_graph(llm, retriever, prompts):
    """Build RAG workflow for compliance assistance"""
    
    def retrieve_node(state):
        """Retrieve relevant documents from vector store"""
        query = state["question"]
        docs = retriever.invoke(query)
        return {"retrieved_docs": docs}
    
    def answer_node(state):
        """Generate answer using retrieved context"""
        docs = state.get("retrieved_docs", [])
        context = "\n\n".join([
            f"[{i+1}] source={d.metadata.get('source','?')}\n{d.page_content}"
            for i, d in enumerate(docs)
        ])
        
        msg = prompts.answer_prompt.format_messages(
            question=state["question"], 
            context=context
        )
        response = llm.invoke(msg)
        return {"answer": response.content}
    
    # Build workflow graph
    graph = StateGraph(RagState)
    graph.add_node("retrieve", retrieve_node)
    graph.add_node("answer", answer_node)
    graph.set_entry_point("retrieve")
    graph.add_edge("retrieve", "answer")
    graph.add_edge("answer", END)
    
    return graph.compile()
```

## API Verification and Testing

### 1. Azure OpenAI API Test
```python
# scripts/test_azure_openai.py
async def test_azure_openai():
    from app.ai.llm_factory import build_chat_llm, build_embeddings
    from app.core.settings import get_settings
    
    settings = get_settings()
    llm = build_chat_llm(settings)
    embeddings = build_embeddings(settings)
    
    # Test chat completion
    try:
        response = llm.invoke("Test message for manufacturing compliance")
        print(f"✅ Chat completion works: {response.content[:100]}...")
    except Exception as e:
        print(f"❌ Chat completion failed: {e}")
    
    # Test embeddings
    try:
        test_text = "Manufacturing deviation for temperature control"
        embedding = embeddings.embed_query(test_text)
        print(f"✅ Embeddings work: dimension {len(embedding)}")
    except Exception as e:
        print(f"❌ Embeddings failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_azure_openai())
```

### 2. Pinecone API Test
```python
# scripts/test_pinecone.py
def test_pinecone():
    from app.rag.pinecone_store import PineconeIndexManager, PineconeConfig
    from app.ai.llm_factory import build_embeddings
    from app.core.settings import get_settings
    
    settings = get_settings()
    config = PineconeConfig(
        api_key=settings.pinecone_api_key,
        index_name=settings.pinecone_index,
        cloud=settings.pinecone_cloud,
        region=settings.pinecone_region
    )
    
    # Test index creation
    try:
        manager = PineconeIndexManager(config)
        embeddings = build_embeddings(settings)
        probe = embeddings.embed_query("test")
        manager.ensure_index(len(probe))
        print("✅ Pinecone index creation works")
    except Exception as e:
        print(f"❌ Pinecone index creation failed: {e}")
    
    # Test vector operations
    try:
        index = manager.get_index()
        test_vector = embeddings.embed_query("manufacturing compliance")
        
        # Test upsert
        index.upsert(vectors=[{
            "id": "test-doc",
            "values": test_vector,
            "metadata": {"text": "test document", "source": "test"}
        }], namespace="test")
        
        # Test query
        results = index.query(
            vector=test_vector,
            top_k=1,
            namespace="test",
            include_metadata=True
        )
        
        print("✅ Pinecone vector operations work")
        print(f"Query results: {len(results['matches'])} matches")
    except Exception as e:
        print(f"❌ Pinecone operations failed: {e}")

if __name__ == "__main__":
    test_pinecone()
```

### 3. MongoDB API Test
```python
# scripts/test_mongodb.py
def test_mongodb():
    from database_setup.MONGODB_SETUP import MongoDBManager
    
    db = MongoDBManager()
    
    # Test connection
    if db.connect():
        print("✅ MongoDB connection works")
        
        # Test deviation creation
        test_deviation = {
            "deviation_id": "TEST-001",
            "type": "Process Parameter",
            "status": "Draft",
            "created_date": datetime.now().isoformat(),
            "created_by": "test_user"
        }
        
        try:
            deviation_id = db.create_deviation(test_deviation)
            print(f"✅ MongoDB deviation creation works: {deviation_id}")
        except Exception as e:
            print(f"❌ MongoDB deviation creation failed: {e}")
        
        # Test query
        try:
            pending = db.get_pending_approvals("Quality Head")
            print(f"✅ MongoDB queries work: {len(pending)} pending approvals")
        except Exception as e:
            print(f"❌ MongoDB queries failed: {e}")
        
        db.disconnect()
    else:
        print("❌ MongoDB connection failed")

if __name__ == "__main__":
    test_mongodb()
```

## Integration Testing Script
```python
# scripts/test_full_integration.py
async def test_full_integration():
    """Test complete API integration"""
    print("🔄 Testing Full API Integration...")
    
    # Test 1: Azure OpenAI
    print("\n1. Testing Azure OpenAI...")
    await test_azure_openai()
    
    # Test 2: Pinecone
    print("\n2. Testing Pinecone...")
    test_pinecone()
    
    # Test 3: MongoDB
    print("\n3. Testing MongoDB...")
    test_mongodb()
    
    # Test 4: End-to-end workflow
    print("\n4. Testing End-to-End Workflow...")
    test_workflow_integration()
    
    print("\n✅ Integration testing complete!")

def test_workflow_integration():
    """Test complete workflow with all APIs"""
    from app.ui.deviation_workflow import DeviationWorkflow
    from app.rag.rag_graph import build_rag_graph
    from app.ai.llm_factory import build_chat_llm, build_embeddings
    from app.core.settings import get_settings
    
    settings = get_settings()
    llm = build_chat_llm(settings)
    embeddings = build_embeddings(settings)
    
    # Create test deviation
    workflow = DeviationWorkflow()
    test_deviation = {
        "type": "Process Parameter",
        "urgency": "High",
        "parameter_affected": "Temperature",
        "current_value": "72",
        "requested_value": "75",
        "justification": "Equipment sensor issue"
    }
    
    # Test workflow
    deviation = workflow.create_deviation(test_deviation)
    print(f"✅ Workflow creation works: {deviation['deviation_id']}")
    
    # Test approval
    updated = workflow.process_approval(deviation, "Production Supervisor", "Approve", "Acceptable")
    print(f"✅ Workflow approval works: {updated['status']}")
    
    # Test RAG
    rag_graph = build_rag_graph(llm=llm, retriever=None)
    print("✅ RAG graph creation works")

if __name__ == "__main__":
    asyncio.run(test_full_integration())
```

## API Rate Limits and Quotas

### Azure OpenAI
- **Quotas**: Based on your Azure subscription
- **Rate Limits**: Varies by deployment type
- **Best Practices**: Implement exponential backoff for retries

### Pinecone
- **Free Tier**: 1 index, 100k vectors, 5GB storage
- **Paid Tiers**: Scales with usage
- **Rate Limits**: 100 requests/second (adjustable)

### MongoDB
- **Local**: No rate limits
- **Atlas Cloud**: Based on cluster tier
- **Connection Limits**: 500 connections per cluster

## Error Handling and Monitoring

### 1. API Error Handling
```python
import asyncio
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=4, max=10)
)
async def call_api_with_retry(api_call, *args, **kwargs):
    """Call API with retry logic"""
    try:
        return await api_call(*args, **kwargs)
    except Exception as e:
        print(f"API call failed: {e}")
        raise

# Usage
response = await call_api_with_retry(llm.ainvoke, "test message")
```

### 2. Health Monitoring
```python
def check_api_health():
    """Check health of all external APIs"""
    health_status = {
        "azure_openai": check_azure_health(),
        "pinecone": check_pinecone_health(),
        "mongodb": check_mongodb_health()
    }
    
    return health_status

def check_azure_health():
    try:
        llm = build_chat_llm(get_settings())
        response = llm.invoke("health check")
        return {"status": "healthy", "response_time": 0.5}
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}
```

## Security Considerations

### 1. API Key Management
- Store API keys in environment variables
- Rotate keys regularly
- Use Azure Key Vault for production
- Implement key access logging

### 2. Data Encryption
- Encrypt sensitive data in transit (HTTPS/TLS)
- Encrypt data at rest in MongoDB
- Use Pinecone's built-in encryption
- Implement field-level encryption for PII

### 3. Access Control
- Implement JWT-based authentication
- Role-based access control (RBAC)
- API rate limiting per user
- Audit all API access

This API documentation provides comprehensive integration details for all external services used in the manufacturing deviation management system.
