# Hackathon AI Solutions Framework - Complete Guide

## Overview

This framework provides a **modular, configurable AI platform** designed specifically for hackathons. It enables quick adaptation to different problem statements while maintaining a clean, structured codebase.

## Key Features

### 1. **Modular AI Solution Registry**
- **RAG Assistant**: Document-based Q&A with semantic search
- **Prediction Agent**: Time series forecasting and classification
- **Classification Engine**: Text and document categorization
- **Optimization Engine**: Resource allocation and decision support

### 2. **Configuration-Driven Architecture**
- **Problem Statement Templates**: Pre-configured for different domains
- **Quick Switching**: Change problem statements without code changes
- **Environment-Based Configuration**: All settings via `.env` file

### 3. **Standardized Interfaces**
- **Common Input/Output**: All AI solutions follow the same interface
- **Validation Framework**: Built-in input validation and error handling
- **Testing Suite**: Automated testing for all AI solutions

## Quick Start

### 1. Setup Environment
```bash
# Create virtual environment
python -m venv .venv
.\.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your API keys and settings
```

### 2. Run the Application
```bash
# Run enhanced Streamlit app
streamlit run app/enhanced_streamlit_app.py

# Or run original app
streamlit run app/streamlit_app.py
```

### 3. Switch Problem Statements
Use the sidebar to select from available problem statements:
- Manufacturing Deviation Management
- Healthcare Patient Management
- Finance Risk Assessment
- Retail Inventory Optimization

## Architecture Overview

```
Hackathon AI Framework
|
|-- app/
|   |-- ai/                     # AI Solutions
|   |   |-- solution_registry.py    # Solution registry and base classes
|   |   |-- prediction_agent.py     # Prediction and forecasting
|   |   |-- classification_engine.py # Text classification
|   |   |-- optimization_engine.py   # Optimization algorithms
|   |   |-- ai_manager.py           # Central AI manager
|   |   |-- test_framework.py       # Testing framework
|   |   |-- llm_factory.py          # LLM client factory
|   |-- core/                   # Configuration and settings
|   |   |-- settings.py             # Environment settings
|   |   |-- problem_config.py       # Problem statement configs
|   |-- rag/                    # RAG components (existing)
|   |   |-- rag_graph.py            # LangGraph RAG pipeline
|   |   |-- pinecone_store.py       # Vector database
|   |   |-- chunking.py             # Document chunking
|   |-- enhanced_streamlit_app.py  # Enhanced UI with all solutions
```

## AI Solutions

### 1. RAG Assistant

**Purpose**: Document-based Q&A with semantic search and citations

**Use Cases**:
- Compliance and regulatory queries
- Knowledge base assistance
- Document analysis

**Configuration**:
```python
{
    "solution_type": "rag",
    "namespace": "fssai",           # Pinecone namespace
    "top_k": 5,                     # Number of documents to retrieve
    "prompt_template": "compliance_assistant"
}
```

**API Usage**:
```python
ai_manager = get_ai_manager()
result = ai_manager.process_request(
    "compliance_query", 
    {"question": "What are the temperature requirements?"}
)
```

### 2. Prediction Agent

**Purpose**: Time series forecasting, risk assessment, and anomaly detection

**Use Cases**:
- Demand forecasting
- Risk prediction
- Anomaly detection
- Trend analysis

**Configuration**:
```python
{
    "solution_type": "prediction",
    "prediction_type": "time_series",  # Options: time_series, classification, anomaly_detection
    "time_horizon": 7,                 # Prediction periods
    "confidence_threshold": 0.8
}
```

**API Usage**:
```python
result = ai_manager.process_request(
    "risk_assessment",
    {
        "historical_data": [1.0, 1.2, 1.5, 1.8, 2.1],
        "target_variable": "temperature_deviation",
        "context": {"process": "pasteurization"}
    }
)
```

### 3. Classification Engine

**Purpose**: Text and document categorization

**Use Cases**:
- Document routing
- Sentiment analysis
- Risk classification
- Content categorization

**Configuration**:
```python
{
    "solution_type": "classification",
    "classification_type": "risk_classification",  # Options: text_classification, sentiment_analysis, document_categorization, risk_classification
    "confidence_threshold": 0.7,
    "multi_label": False
}
```

**API Usage**:
```python
result = ai_manager.process_request(
    "deviation_classification",
    {
        "text": "CRITICAL: Temperature exceeded safety limits",
        "metadata": {"severity": "critical"}
    }
)
```

### 4. Optimization Engine

**Purpose**: Resource allocation and decision optimization

**Use Cases**:
- Resource scheduling
- Cost optimization
- Efficiency improvement
- Portfolio optimization

**Configuration**:
```python
{
    "solution_type": "optimization",
    "optimization_type": "resource_allocation",  # Options: resource_allocation, cost_optimization, scheduling, efficiency, quality
    "objective": "minimize_cost",                # Options: minimize_cost, maximize_utilization, maximize_quality, balanced
    "optimization_method": "greedy"
}
```

**API Usage**:
```python
result = ai_manager.process_request(
    "resource_optimization",
    {
        "resources": {"labor": 100, "equipment": 50},
        "demands": [
            {"id": "order1", "resources": {"labor": 20}, "priority": 1}
        ]
    }
)
```

## Problem Statement Configuration

### Creating New Problem Statements

1. **Define Configuration**:
```python
from app.core.problem_config import ProblemStatementConfig, SolutionConfig

new_config = ProblemStatementConfig(
    name="my_problem",
    domain=ProblemDomain.MANUFACTURING,
    description="My custom problem statement",
    solutions=[
        SolutionConfig(
            solution_type=AISolutionType.RAG,
            name="rag_assistant",
            enabled=True,
            config={"namespace": "my_namespace"}
        )
    ]
)
```

2. **Register Configuration**:
```python
config_manager = get_config_manager()
config_manager.register_config(new_config)
```

### Available Domains
- Manufacturing
- Healthcare
- Finance
- Retail
- Education
- Logistics
- Energy
- Agriculture

### Pre-configured Problem Statements

#### 1. Manufacturing Deviation Management
- **Domain**: Manufacturing
- **Solutions**: RAG Compliance Assistant, Risk Prediction, Deviation Classification
- **Features**: Workflow management, approval chains, compliance tracking

#### 2. Healthcare Patient Management
- **Domain**: Healthcare
- **Solutions**: Patient Risk Prediction, Medical Knowledge Assistant, Symptom Classification
- **Features**: Risk assessment, treatment guidelines, care pathways

#### 3. Finance Risk Assessment
- **Domain**: Finance
- **Solutions**: Fraud Detection, Credit Risk Prediction, Portfolio Optimization
- **Features**: Transaction monitoring, risk scoring, investment optimization

#### 4. Retail Inventory Optimization
- **Domain**: Retail
- **Solutions**: Demand Forecasting, Inventory Optimization, Product Recommendation
- **Features**: Sales prediction, stock management, customer analytics

## Testing Framework

### Running Tests

1. **UI Testing**: Use the Testing tab in the Streamlit app
2. **Programmatic Testing**:
```python
from app.ai.test_framework import get_test_framework

test_framework = get_test_framework()
results = test_framework.run_test_suite("manufacturing_deviation")
report = test_framework.generate_test_report(results)
```

### Test Suites

Each problem statement has a comprehensive test suite covering:
- **Functional Tests**: Verify each AI solution works correctly
- **Performance Tests**: Check response times and confidence levels
- **Integration Tests**: Test solution combinations
- **Validation Tests**: Input validation and error handling

### Custom Tests

Add custom test cases to existing suites:
```python
from app.ai.test_framework import TestCase, TestSuite

custom_test = TestCase(
    name="my_test",
    request_type="compliance_query",
    input_data={"question": "My test question"},
    expected_output={"answer_contains": ["expected", "terms"]},
    validation_rules={"min_confidence": 0.8}
)
```

## Configuration Management

### Environment Variables (.env)

```bash
# LLM Configuration
OPENAI_BASE_URL=https://your-azure-endpoint
OPENAI_API_KEY=your-api-key
OPENAI_CHAT_MODEL=azure_ai/your-model
OPENAI_EMBEDDINGS_MODEL=azure_ai/embedding-model

# Pinecone Configuration
PINECONE_API_KEY=your-pinecone-key
PINECONE_INDEX=your-index-name
PINECONE_CLOUD=aws
PINECONE_REGION=us-east-1

# RAG Configuration
RAG_NAMESPACE=fssai
RAG_TOP_K=5
RAG_CHUNK_SIZE=900
RAG_CHUNK_OVERLAP=150
```

### Runtime Configuration

Use the Streamlit sidebar to override settings at runtime:
- Problem statement selection
- AI solution configuration
- Model parameters (temperature, confidence thresholds)
- RAG parameters (top_k, namespace)

## Development Guide

### Adding New AI Solutions

1. **Create Solution Class**:
```python
from app.ai.solution_registry import AISolution, register_solution

@register_solution
class MySolution(AISolution):
    def get_solution_info(self):
        return SolutionConfig(
            solution_type=SolutionType.CUSTOM,
            name="my_solution",
            description="My custom AI solution",
            # ... configuration
        )
    
    def process(self, input_data):
        # Implementation here
        return {"result": "processed"}
```

2. **Register Solution**:
```python
# Solution is automatically registered via @register_solution decorator
```

3. **Add to Problem Configurations**:
```python
# Add to relevant problem statement configurations
solutions.append(SolutionConfig(
    solution_type=AISolutionType.CUSTOM,
    name="my_solution",
    enabled=True
))
```

### Extending Problem Domains

1. **Add New Domain**:
```python
class ProblemDomain(Enum):
    # ... existing domains
    MY_DOMAIN = "my_domain"
```

2. **Create Configuration**:
```python
my_config = ProblemStatementConfig(
    name="my_domain_problem",
    domain=ProblemDomain.MY_DOMAIN,
    # ... configuration
)
```

## Deployment

### Production Deployment

1. **Environment Setup**:
```bash
# Set production environment variables
export ENVIRONMENT=production
export LOG_LEVEL=INFO
```

2. **Run with Gunicorn** (for API deployment):
```bash
gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.api:app
```

3. **Streamlit Cloud Deployment**:
```bash
# Deploy to Streamlit Cloud
streamlit run app/enhanced_streamlit_app.py --server.port $PORT
```

### Docker Deployment

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8501

CMD ["streamlit", "run", "app/enhanced_streamlit_app.py"]
```

## Troubleshooting

### Common Issues

1. **Pinecone Connection**:
   - Verify API key and index name
   - Check namespace configuration
   - Ensure proper cloud/region settings

2. **LLM API Errors**:
   - Verify base URL and API key
   - Check model name and availability
   - Review rate limits and quotas

3. **Solution Registration**:
   - Ensure proper decorator usage
   - Check import statements
   - Verify configuration schema

### Debug Mode

Enable debug logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Performance Optimization

1. **Caching**: Enable Redis caching for AI responses
2. **Batch Processing**: Use batch processing for multiple requests
3. **Async Operations**: Implement async for I/O-bound operations

## Best Practices

### Hackathon Strategy

1. **Start with MVP**: Focus on core functionality first
2. **Use Existing Templates**: Leverage pre-configured problem statements
3. **Test Early**: Use the testing framework to validate solutions
4. **Iterate Quickly**: Use configuration switches to test different approaches

### Code Organization

1. **Modular Design**: Keep solutions independent and reusable
2. **Configuration-First**: Make everything configurable via environment
3. **Standard Interfaces**: Use common input/output formats
4. **Comprehensive Testing**: Test all solutions and configurations

### Documentation

1. **API Documentation**: Document all solution interfaces
2. **Configuration Guide**: Explain all configuration options
3. **Examples**: Provide usage examples for each solution
4. **Troubleshooting**: Include common issues and solutions

## Support and Extensions

### Getting Help

1. **Review Documentation**: Check this guide first
2. **Examine Examples**: Look at existing problem statements
3. **Run Tests**: Use the testing framework to validate
4. **Check Logs**: Enable debug logging for detailed errors

### Contributing

1. **Follow Patterns**: Use existing code patterns and conventions
2. **Add Tests**: Include comprehensive tests for new features
3. **Update Documentation**: Keep documentation current
4. **Version Control**: Use proper version control for changes

## Quick Reference

### Essential Commands
```bash
# Run application
streamlit run app/enhanced_streamlit_app.py

# Run tests
python -m pytest app/ai/test_framework.py

# Switch problem statement
python -c "from app.core.problem_config import switch_problem_statement; switch_problem_statement('healthcare_patient_management')"
```

### Key Classes and Functions
- `get_ai_manager()`: Central AI manager instance
- `get_config_manager()`: Configuration manager
- `get_test_framework()`: Testing framework
- `switch_problem_statement(name)`: Change active problem
- `ai_manager.process_request(type, data)`: Process AI request

### Configuration Locations
- `.env`: Environment variables
- `app/core/settings.py`: Default settings
- `app/core/problem_config.py`: Problem statement configs
- Streamlit sidebar: Runtime configuration

This framework provides a solid foundation for hackathon success with maximum flexibility and minimal setup time. Good luck with your hackathon!
