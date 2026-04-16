# Manufacturing Deviation Management System - Execution Guide

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Environment Setup](#environment-setup)
3. [Configuration](#configuration)
4. [Running the Application](#running-the-application)
5. [Sample Data Management](#sample-data-management)
6. [Testing the System](#testing-the-system)
7. [Troubleshooting](#troubleshooting)
8. [Production Deployment](#production-deployment)

## 1. Prerequisites

### Required Software
- **Python 3.8+** (Recommended: Python 3.12)
- **Node.js 16+** (for any frontend dependencies)
- **Git** (for version control)

### Required Python Packages
```bash
streamlit>=1.28.0
langchain>=0.1.0
langchain-openai>=0.1.0
langchain-community>=0.0.10
langgraph>=0.0.20
pinecone-client>=3.0.0
python-dotenv>=1.0.0
pandas>=2.0.0
pypdf>=3.17.0
openai>=1.0.0
httpx>=0.25.0
```

### External Services Required
- **Azure OpenAI Account** (or OpenAI API key)
- **Pinecone Vector Database** (Free tier available)
- **Optional**: Ollama for local models

## 2. Environment Setup

### Step 1: Clone the Repository
```bash
git clone <repository-url>
cd hackathonT14-feature-v1
```

### Step 2: Create Virtual Environment
```bash
# Using venv
python -m venv venv

# Activate on Windows
venv\Scripts\activate

# Activate on Linux/Mac
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Verify Installation
```bash
python -c "import streamlit; print('Streamlit version:', streamlit.__version__)"
python -c "import langchain; print('LangChain installed successfully')"
```

## 3. Configuration

### Step 1: Environment Variables
Copy the example environment file:
```bash
cp .env.example .env
```

### Step 2: Configure Azure OpenAI
Edit `.env` file with your credentials:
```env
# Azure OpenAI Configuration
OPENAI_BASE_URL=https://your-resource.openai.azure.com/
OPENAI_API_KEY=your-azure-openai-key
OPENAI_CHAT_MODEL=azure_ai/genailab-maas-DeepSeek-V3-0324
OPENAI_EMBEDDINGS_MODEL=azure/genailab-maas-text-embedding-3-large

# Alternative: Standard OpenAI
# OPENAI_BASE_URL=https://api.openai.com/v1
# OPENAI_API_KEY=your-openai-key
# OPENAI_CHAT_MODEL=gpt-4
# OPENAI_EMBEDDINGS_MODEL=text-embedding-3-large
```

### Step 3: Configure Pinecone
```env
# Pinecone Configuration
PINECONE_API_KEY=your-pinecone-api-key
PINECONE_INDEX=hackathon-rag
PINECONE_CLOUD=aws
PINECONE_REGION=us-west-2

# Optional: Use existing index host
# PINECONE_HOST=https://your-index-host.pinecone.io
```

### Step 4: RAG Configuration
```env
# RAG System Configuration
RAG_NAMESPACE=manufacturing
RAG_TOP_K=5
RAG_CHUNK_SIZE=900
RAG_CHUNK_OVERLAP=150
```

## 4. Running the Application

### Option 1: Main Manufacturing Application (Recommended)
```bash
streamlit run app/main_app.py
```
This launches the manufacturing deviation management system with:
- Business process-focused UI
- Sample data automatically loaded
- AI systems integrated
- Admin panel for data management

### Option 2: Original RAG System
```bash
streamlit run app/streamlit_app.py
```
This launches the generic RAG interface for testing document ingestion and Q&A.

### Option 3: Development Mode
```bash
streamlit run app/main_app.py --server.port 8501 --server.development true
```

### Access URLs
- **Local**: http://localhost:8501
- **Network**: http://your-local-ip:8501
- **External**: http://your-external-ip:8501 (if configured)

## 5. Sample Data Management

### Automatic Loading
The manufacturing application automatically loads sample data on first run:
- 15 deviation records
- 3 SOP documents
- 6 user profiles

### Manual Data Generation
```bash
cd app/ui
python sample_data_generator.py
```
This creates:
- `sample_data/deviations.json`
- `sample_data/sops.json`
- `sample_data/users.json`

### Admin Panel Features
In the manufacturing application sidebar:
- **Generate New Sample Data**: Adds 5 more deviation records
- **Clear All Data**: Resets all session data
- **Load Initial Data**: Restores original sample dataset

## 6. Testing the System

### Basic Functionality Test
1. **Dashboard Verification**
   - Check metrics display correctly
   - Verify sample data loaded
   - Test user role permissions

2. **Create Deviation Test**
   - Fill out deviation form
   - Click "AI Assistance" button
   - Verify risk scoring works
   - Check compliance mapping

3. **Approval Workflow Test**
   - Navigate to Approval Queue
   - Process an approval decision
   - Verify audit trail creation
   - Check status updates

4. **AI Assistant Test**
   - Ask compliance questions
   - Verify RAG responses with citations
   - Test SOP search functionality

### Integration Testing
```bash
# Test AI models
python -c "
from app.ai.llm_factory import build_chat_llm, build_embeddings
from app.core.settings import get_settings
settings = get_settings()
llm = build_chat_llm(settings)
embeddings = build_embeddings(settings)
print('AI models configured successfully')
"

# Test Pinecone connection
python -c "
from app.rag.pinecone_store import PineconeIndexManager, PineconeConfig
from app.core.settings import get_settings
settings = get_settings()
config = PineconeConfig(
    api_key=settings.pinecone_api_key,
    index_name=settings.pinecone_index,
    cloud=settings.pinecone_cloud,
    region=settings.pinecone_region
)
manager = PineconeIndexManager(config)
print('Pinecone connection successful')
"
```

## 7. Troubleshooting

### Common Issues

#### Issue 1: Module Not Found
```bash
Error: ModuleNotFoundError: No module named 'app'
```
**Solution**: Ensure you're running from the project root directory and Python path is set correctly.

#### Issue 2: Azure OpenAI Connection
```bash
Error: Invalid API key or endpoint
```
**Solution**: Verify `.env` file has correct Azure OpenAI credentials and endpoint URL.

#### Issue 3: Pinecone Connection
```bash
Error: Pinecone connection failed
```
**Solution**: Check Pinecone API key and index name. Ensure index exists or set `PINECONE_HOST` for existing index.

#### Issue 4: Streamlit Port Already in Use
```bash
Error: Port 8501 is already in use
```
**Solution**: Use different port:
```bash
streamlit run app/main_app.py --server.port 8502
```

#### Issue 5: Sample Data Not Loading
**Solution**: Check session state initialization in `main_app.py`. Restart the application.

### Debug Mode
Enable debug logging:
```bash
streamlit run app/main_app.py --logger.level debug
```

### Environment Validation
Run validation script:
```bash
python -c "
import os
from dotenv import load_dotenv
load_dotenv()
required_vars = ['OPENAI_API_KEY', 'PINECONE_API_KEY']
missing = [var for var in required_vars if not os.getenv(var)]
if missing:
    print(f'Missing environment variables: {missing}')
else:
    print('All required environment variables set')
"
```

## 8. Production Deployment

### Docker Deployment
Create `Dockerfile`:
```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "app/main_app.py", "--server.port", "8501", "--server.address", "0.0.0.0"]
```

Build and run:
```bash
docker build -t manufacturing-deviation-system .
docker run -p 8501:8501 manufacturing-deviation-system
```

### Cloud Deployment

#### Streamlit Cloud
1. Push code to GitHub repository
2. Connect to Streamlit Cloud
3. Configure environment variables in cloud dashboard
4. Deploy

#### Azure App Service
1. Create Azure App Service
2. Configure environment variables
3. Deploy using GitHub Actions or Azure DevOps
4. Set up custom domain and SSL

### Security Considerations
- Store API keys in secure environment variables
- Enable authentication for production use
- Implement rate limiting for API calls
- Use HTTPS for all communications
- Regular security updates for dependencies

### Monitoring and Maintenance
- Set up application monitoring (Azure Monitor, etc.)
- Implement logging for troubleshooting
- Regular backup of vector database
- Performance optimization for large datasets

## 9. Performance Optimization

### Vector Database Optimization
- Use appropriate Pinecone index size
- Implement metadata filtering for faster queries
- Consider namespace separation for different document types

### AI Model Optimization
- Use appropriate model sizes for your use case
- Implement caching for frequently asked questions
- Consider model fine-tuning for domain-specific terminology

### Application Optimization
- Enable Streamlit caching for expensive operations
- Optimize data loading and processing
- Implement pagination for large datasets

## 10. Customization Guide

### Adding New Deviation Types
1. Update `DeviationType` enum in `deviation_workflow.py`
2. Add type-specific approval chains
3. Update sample data generator
4. Add UI elements in manufacturing dashboard

### Custom AI Prompts
1. Create new prompt templates in `manufacturing_deviation_prompts.py`
2. Update prompt loader to include new prompts
3. Test with sample data

### Integrating External Systems
1. Add API clients for MES/ERP systems
2. Implement data synchronization
3. Update workflow to use external data
4. Add authentication and error handling

## Quick Start Summary

```bash
# 1. Setup
git clone <repo>
cd hackathonT14-feature-v1
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

# 2. Configure
cp .env.example .env
# Edit .env with your API keys

# 3. Run
streamlit run app/main_app.py

# 4. Access
# Open http://localhost:8501 in your browser
```

The system is now ready for demonstration and testing with all AI systems integrated and sample data loaded!
