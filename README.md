# Hackathon RAG Template (Streamlit + LangGraph + Pinecone)

This repo is a **config-first**, reusable template for hackathon problem statements that require:

- **RAG (Retrieval-Augmented Generation)**
- **Semantic search**
- **Pinecone** vector database
- **LangChain** + **LangGraph** orchestration
- **Streamlit** UI

## Quickstart

### 1) Create venv (recommended)

```bash
python -m venv .venv
.\.venv\Scripts\activate
```

### 2) Install dependencies

```bash
pip install -r requirements.txt
```

### 3) Configure environment

Copy `.env.example` to `.env` and fill values:

- LLM:
  - `OPENAI_BASE_URL` (Azure “base_url” provided at hackathon)
  - `OPENAI_API_KEY`
  - `OPENAI_CHAT_MODEL` (e.g. `azure_ai/genailab-maas-DeepSeek-V3-0324`)
- Embeddings:
  - `OPENAI_EMBEDDINGS_MODEL` (e.g. `azure/genailab-maas-text-embedding-3-large`)
- Pinecone:
  - `PINECONE_API_KEY`
  - `PINECONE_INDEX`
  - `PINECONE_CLOUD` + `PINECONE_REGION` (or set `PINECONE_HOST` if using a serverless host URL)

### 4) Run the app

```bash
streamlit run app/streamlit_app.py
```

## Documentation

- `docs/problemStatement1_draft.md`: cleaned sample statement (for reference)
- `docs/configuration_playbook.md`: what to change for different final problem statements

