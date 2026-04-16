# Manufacturing Deviation Management System - Architecture Deep Dive

## Table of Contents
1. [System Overview](#system-overview)
2. [Architecture Diagram](#architecture-diagram)
3. [Backend Integration](#backend-integration)
4. [API Architecture](#api-architecture)
5. [Data Flow Analysis](#data-flow-analysis)
6. [AI Systems Integration](#ai-systems-integration)
7. [Component Interaction](#component-interaction)
8. [Scalability Considerations](#scalability-considerations)

## System Overview

The Manufacturing Deviation Management System is built as a **Streamlit-based web application** with **AI-infused backend services**. While the current MVP uses session state for data persistence, the architecture is designed for easy integration with enterprise systems.

### Current State (MVP)
- **Frontend**: Streamlit UI with business process focus
- **Backend Logic**: Python modules for workflow management
- **AI Services**: Azure OpenAI + Pinecone vector database
- **Data Storage**: Session state + JSON files (demo mode)

### Production Ready Architecture
- **Frontend**: Streamlit (can be replaced with React/Angular)
- **Backend API**: FastAPI/Flask REST APIs
- **AI Services**: Same AI stack with enterprise scaling
- **Database**: PostgreSQL + Redis for caching
- **Integration**: MES/ERP system connectors

## Architecture Diagram

```mermaid
graph TB
    subgraph "Frontend Layer"
        UI[Streamlit Dashboard]
        PROFILE[User Profile Management]
        ADMIN[Admin Panel]
    end
    
    subgraph "Application Layer"
        WORKFLOW[Deviation Workflow Engine]
        AI_MGR[AI Manager]
        AUTH[Authentication Service]
        VALIDATOR[Data Validator]
    end
    
    subgraph "AI Services Layer"
        RAG[RAG Compliance Assistant]
        LLM[Azure OpenAI LLM]
        EMBEDDINGS[Embedding Service]
        PROMPTS[Prompt Manager]
    end
    
    subgraph "Data Layer"
        VECTOR[Pinecone Vector DB]
        SESSION[Session State]
        FILES[JSON Files]
        CACHE[Redis Cache]
    end
    
    subgraph "External Systems"
        MES[MES System]
        ERP[ERP System]
        COMPLIANCE[Compliance DB]
    end
    
    UI --> WORKFLOW
    UI --> AI_MGR
    PROFILE --> AUTH
    
    WORKFLOW --> AI_MGR
    WORKFLOW --> VALIDATOR
    WORKFLOW --> SESSION
    
    AI_MGR --> RAG
    AI_MGR --> LLM
    AI_MGR --> PROMPTS
    
    RAG --> EMBEDDINGS
    RAG --> VECTOR
    
    WORKFLOW -.-> MES
    WORKFLOW -.-> ERP
    RAG -.-> COMPLIANCE
    
    SESSION --> FILES
    WORKFLOW --> CACHE
```

## Backend Integration

### Current MVP Integration

**1. Session State Management**
```python
# Current: In-memory session storage
st.session_state.deviations = []
st.session_state.user_profile = {}
st.session_state.ai_analyses = []

# Production: Database integration
class DeviationService:
    def create_deviation(self, data):
        # Database insertion
        pass
    
    def get_pending_approvals(self, user_role):
        # Role-based queries
        pass
```

**2. Workflow Engine Integration**
```python
# Current: In-memory workflow
class DeviationWorkflow:
    def process_approval(self, deviation, approver, decision):
        # Process approval logic
        pass

# Production: Service layer with persistence
class WorkflowService:
    def __init__(self, db_connection, ai_service):
        self.db = db_connection
        self.ai = ai_service
    
    async def process_approval(self, deviation_id, approver, decision):
        # Database transaction + AI analysis
        pass
```

### Production Backend Integration

**1. REST API Endpoints**
```python
# FastAPI backend structure
from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session

app = FastAPI()

@app.post("/api/deviations")
async def create_deviation(deviation: DeviationCreate, db: Session = Depends(get_db)):
    workflow_service = WorkflowService(db, ai_service)
    return await workflow_service.create_deviation(deviation)

@app.get("/api/deviations/pending/{user_role}")
async def get_pending_approvals(user_role: str, db: Session = Depends(get_db)):
    return await workflow_service.get_pending_approvals(user_role)

@app.post("/api/deviations/{id}/approve")
async def approve_deviation(id: int, approval: ApprovalRequest, db: Session = Depends(get_db)):
    return await workflow_service.process_approval(id, approval.approver, approval.decision)
```

**2. Database Schema**
```sql
-- Production database structure
CREATE TABLE deviations (
    id SERIAL PRIMARY KEY,
    deviation_id VARCHAR(20) UNIQUE,
    type VARCHAR(100),
    status VARCHAR(50),
    created_by VARCHAR(100),
    created_at TIMESTAMP,
    risk_score INTEGER,
    ai_analysis JSONB,
    approval_chain JSONB,
    approval_history JSONB
);

CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(100) UNIQUE,
    role VARCHAR(50),
    permissions JSONB
);

CREATE TABLE audit_trail (
    id SERIAL PRIMARY KEY,
    deviation_id VARCHAR(20),
    action VARCHAR(100),
    actor VARCHAR(100),
    timestamp TIMESTAMP,
    details JSONB
);
```

## API Architecture

### Internal APIs (Current MVP)

**1. AI Service API**
```python
class AIService:
    def analyze_deviation(self, deviation_data):
        """AI analysis endpoint"""
        prompt = self.prompts['risk_assessment']
        return self.llm.invoke(prompt.format(**deviation_data))
    
    def get_compliance_info(self, query):
        """RAG compliance endpoint"""
        docs = self.vector_store.similarity_search(query, k=5)
        return self.rag_chain.invoke({"question": query, "context": docs})
```

**2. Workflow Service API**
```python
class WorkflowService:
    def create_deviation(self, data):
        """Create new deviation"""
        deviation = self.workflow.create_deviation(data)
        ai_analysis = self.ai_service.analyze_deviation(deviation)
        deviation['ai_analysis'] = ai_analysis
        return deviation
    
    def process_approval(self, deviation_id, approver, decision):
        """Process approval decision"""
        deviation = self.get_deviation(deviation_id)
        updated = self.workflow.process_approval(deviation, approver, decision)
        self.audit_service.log_action(deviation_id, "approval", approver, decision)
        return updated
```

### External APIs (Production Integration)

**1. MES System Integration**
```python
class MESConnector:
    def __init__(self, api_endpoint, auth_token):
        self.endpoint = api_endpoint
        self.auth = auth_token
    
    async def get_production_data(self, plant_line, time_range):
        """Get real-time production data"""
        async with aiohttp.ClientSession() as session:
            headers = {"Authorization": f"Bearer {self.auth}"}
            async with session.get(f"{self.endpoint}/production/{plant_line}", headers=headers) as resp:
                return await resp.json()
    
    async def update_production_parameters(self, line_id, parameters):
        """Update production parameters via deviation"""
        async with aiohttp.ClientSession() as session:
            async with session.post(f"{self.endpoint}/parameters/{line_id}", json=parameters) as resp:
                return await resp.json()
```

**2. ERP System Integration**
```python
class ERPConnector:
    def __init__(self, sap_endpoint, credentials):
        self.endpoint = sap_endpoint
        self.credentials = credentials
    
    async def get_material_info(self, material_id):
        """Get material specifications from ERP"""
        # SAP RFC call or REST API
        pass
    
    async def update_production_order(self, order_id, deviation_data):
        """Update production order with deviation info"""
        # SAP BAPI call
        pass
```

## Data Flow Analysis

### Deviation Creation Flow
```mermaid
sequenceDiagram
    participant User
    participant UI as Streamlit UI
    participant WF as Workflow Engine
    participant AI as AI Service
    participant DB as Database
    participant MES as MES System
    
    User->>UI: Create Deviation
    UI->>WF: Submit deviation data
    WF->>AI: Analyze deviation
    AI->>WF: Risk assessment + recommendations
    WF->>DB: Store deviation with AI analysis
    WF->>MES: Update production parameters (if approved)
    WF->>UI: Return confirmation
    UI->>User: Show deviation status
```

### Approval Flow
```mermaid
sequenceDiagram
    participant Approver
    participant UI as Streamlit UI
    participant WF as Workflow Engine
    participant AI as AI Service
    participant DB as Database
    participant Audit as Audit Service
    
    Approver->>UI: Review pending deviation
    UI->>WF: Get deviation details
    WF->>DB: Retrieve deviation
    WF->>AI: Generate approval recommendation
    AI->>WF: Recommendation + risk analysis
    WF->>UI: Display AI packet
    Approver->>UI: Approve/Reject
    UI->>WF: Process decision
    WF->>DB: Update deviation status
    WF->>Audit: Log approval action
    WF->>MES: Execute approved changes
    UI->>Approver: Confirmation
```

### AI Compliance Query Flow
```mermaid
sequenceDiagram
    participant User
    participant UI as Streamlit UI
    participant RAG as RAG Service
    participant Vector as Pinecone
    participant LLM as Azure OpenAI
    
    User->>UI: Ask compliance question
    UI->>RAG: Query compliance info
    RAG->>Vector: Semantic search
    Vector->>RAG: Relevant documents
    RAG->>LLM: Generate answer with context
    LLM->>RAG: Answer with citations
    RAG->>UI: Formatted response
    UI->>User: Display compliance answer
```

## AI Systems Integration

### 1. RAG Compliance Assistant
```python
class RAGComplianceAssistant:
    def __init__(self, vector_store, llm, prompt_manager):
        self.vector_store = vector_store
        self.llm = llm
        self.prompts = prompt_manager
    
    async def answer_compliance_question(self, question):
        # Step 1: Retrieve relevant documents
        docs = await self.vector_store.similarity_search(question, k=5)
        
        # Step 2: Format context with citations
        context = self._format_context_with_citations(docs)
        
        # Step 3: Generate answer
        prompt = self.prompts.get_compliance_prompt()
        response = await self.llm.ainvoke(prompt.format(
            question=question,
            context=context
        ))
        
        return {
            "answer": response.content,
            "sources": [doc.metadata for doc in docs],
            "citations": self._extract_citations(response.content)
        }
```

### 2. Deviation Analysis Engine
```python
class DeviationAnalysisEngine:
    def __init__(self, llm, prompts, historical_data):
        self.llm = llm
        self.prompts = prompts
        self.historical_data = historical_data
    
    async def analyze_deviation(self, deviation_data):
        # Parallel AI analysis
        tasks = [
            self._assess_risk(deviation_data),
            self._map_compliance(deviation_data),
            self._generate_justification(deviation_data),
            self._analyze_impact(deviation_data)
        ]
        
        results = await asyncio.gather(*tasks)
        
        return {
            "risk_assessment": results[0],
            "compliance_mapping": results[1],
            "justification": results[2],
            "impact_analysis": results[3],
            "recommendations": self._generate_recommendations(results)
        }
```

### 3. Workflow Intelligence
```python
class WorkflowIntelligence:
    def __init__(self, ai_service, pattern_analyzer):
        self.ai = ai_service
        self.patterns = pattern_analyzer
    
    async def optimize_approval_chain(self, deviation):
        # Analyze historical patterns
        similar_deviations = await self.patterns.find_similar(deviation)
        
        # AI recommendation for approval chain
        prompt = self.ai.prompts.get_workflow_prompt()
        recommendation = await self.ai.llm.ainvoke(prompt.format(
            deviation=deviation,
            patterns=similar_deviations
        ))
        
        return self._parse_approval_chain(recommendation.content)
```

## Component Interaction

### Frontend-Backend Communication

**Current MVP (Session State)**
```python
# Direct function calls from UI
def render_deviation_creation():
    if st.form_submit_button("Create Deviation"):
        workflow = DeviationWorkflow()
        deviation = workflow.create_deviation(form_data)
        st.session_state.deviations.append(deviation)
```

**Production (API Calls)**
```python
# HTTP API calls from frontend
async def create_deviation(form_data):
    async with aiohttp.ClientSession() as session:
        async with session.post("/api/deviations", json=form_data) as resp:
            return await resp.json()

# Streamlit integration
def render_deviation_creation():
    if st.form_submit_button("Create Deviation"):
        result = asyncio.run(create_deviation(form_data))
        st.success(f"Deviation {result['id']} created")
```

### AI Service Integration

**Synchronous (Current)**
```python
def process_ai_analysis(deviation):
    llm = build_chat_llm(settings)
    prompt = prompts_from_file("risk_assessment.prompt.txt")
    response = llm.invoke(prompt.format(**deviation))
    return response.content
```

**Asynchronous (Production)**
```python
async def process_ai_analysis(deviation):
    llm = await build_async_chat_llm(settings)
    prompt = await prompts_from_file("risk_assessment.prompt.txt")
    response = await llm.ainvoke(prompt.format(**deviation))
    return response.content
```

## Scalability Considerations

### 1. Horizontal Scaling
```python
# Load balancing for AI services
class AIServiceCluster:
    def __init__(self, service_instances):
        self.instances = service_instances
        self.current = 0
    
    async def process_request(self, request):
        instance = self.instances[self.current % len(self.instances)]
        self.current += 1
        return await instance.process_async(request)
```

### 2. Caching Strategy
```python
# Redis caching for AI responses
class CachedAIService:
    def __init__(self, ai_service, redis_client):
        self.ai = ai_service
        self.cache = redis_client
    
    async def analyze_deviation(self, deviation_data):
        cache_key = f"deviation_analysis:{hash(str(deviation_data))}"
        
        # Check cache first
        cached_result = await self.cache.get(cache_key)
        if cached_result:
            return json.loads(cached_result)
        
        # Process and cache result
        result = await self.ai.analyze_deviation(deviation_data)
        await self.cache.setex(cache_key, 3600, json.dumps(result))
        
        return result
```

### 3. Database Optimization
```sql
-- Indexes for performance
CREATE INDEX idx_deviations_status ON deviations(status);
CREATE INDEX idx_deviations_created_by ON deviations(created_by);
CREATE INDEX idx_audit_deviation_id ON audit_trail(deviation_id);
CREATE INDEX idx_audit_timestamp ON audit_trail(timestamp);

-- Partitioning for large datasets
CREATE TABLE deviations_2024 PARTITION OF deviations
FOR VALUES FROM ('2024-01-01') TO ('2025-01-01');
```

## Integration Examples

### MES System Integration
```python
class ProductionIntegration:
    def __init__(self, mes_connector, workflow_service):
        self.mes = mes_connector
        self.workflow = workflow_service
    
    async def handle_production_anomaly(self, anomaly_data):
        # Auto-create deviation from MES alert
        deviation = {
            "type": "Process Parameter",
            "plant_line": anomaly_data["line"],
            "parameter_affected": anomaly_data["parameter"],
            "current_value": anomaly_data["current"],
            "requested_value": anomaly_data["optimal"],
            "urgency": "High" if anomaly_data["severity"] > 7 else "Medium"
        }
        
        # Create deviation with AI analysis
        result = await self.workflow.create_deviation(deviation)
        
        # If high risk, auto-notify relevant stakeholders
        if result["risk_score"] >= 8:
            await self._send_emergency_alert(result)
        
        return result
```

### ERP System Integration
```python
class SupplyChainIntegration:
    def __init__(self, erp_connector, deviation_service):
        self.erp = erp_connector
        self.deviation = deviation_service
    
    async def handle_material_shortage(self, material_data):
        # Check for approved material substitutions
        substitutions = await self.deviation.get_approved_substitutions(
            material_data["material_id"]
        )
        
        if substitutions:
            # Auto-approve substitution if within policy
            best_option = self._select_optimal_substitution(substitutions)
            await self.erp.update_material_order(
                material_data["order_id"],
                best_option["substitute_material"]
            )
            return best_option
        
        return None
```

## Security Architecture

### 1. Authentication & Authorization
```python
# JWT-based authentication
class AuthenticationService:
    def __init__(self, secret_key):
        self.secret = secret_key
    
    def generate_token(self, user_data):
        payload = {
            "user_id": user_data["id"],
            "username": user_data["username"],
            "role": user_data["role"],
            "permissions": user_data["permissions"],
            "exp": datetime.utcnow() + timedelta(hours=8)
        }
        return jwt.encode(payload, self.secret, algorithm="HS256")
    
    def verify_token(self, token):
        try:
            payload = jwt.decode(token, self.secret, algorithms=["HS256"])
            return payload
        except jwt.ExpiredSignatureError:
            return None
```

### 2. API Security
```python
# Rate limiting and input validation
from fastapi import HTTPException, Depends
from slowapi import Limiter, _rate_limit_exceeded_handler

limiter = Limiter(key_func=get_remote_address)

@app.post("/api/deviations")
@limiter.limit("10/minute")
async def create_deviation(
    deviation: DeviationCreate,
    current_user: User = Depends(get_current_user)
):
    # Validate input
    if deviation.risk_score < 1 or deviation.risk_score > 10:
        raise HTTPException(status_code=400, detail="Invalid risk score")
    
    # Process deviation
    return await deviation_service.create_deviation(deviation, current_user)
```

## Monitoring & Observability

### 1. Application Monitoring
```python
# Prometheus metrics
from prometheus_client import Counter, Histogram, generate_latest

deviation_created = Counter('deviations_created_total', 'Total deviations created')
approval_processed = Counter('approvals_processed_total', 'Total approvals processed')
ai_request_duration = Histogram('ai_request_duration_seconds', 'AI request duration')

@app.post("/api/deviations")
async def create_deviation(deviation: DeviationCreate):
    with ai_request_duration.time():
        result = await deviation_service.create_deviation(deviation)
    
    deviation_created.inc()
    return result
```

### 2. AI Performance Monitoring
```python
class AIMonitor:
    def __init__(self):
        self.request_times = []
        self.error_rates = {}
    
    async def monitor_ai_request(self, service_name, request_func):
        start_time = time.time()
        try:
            result = await request_func()
            duration = time.time() - start_time
            self.request_times.append(duration)
            return result
        except Exception as e:
            self.error_rates[service_name] = self.error_rates.get(service_name, 0) + 1
            raise
```

This architecture provides a comprehensive foundation for enterprise-scale manufacturing deviation management with seamless AI integration and robust backend services.
