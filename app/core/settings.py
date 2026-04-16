from __future__ import annotations

"""
Central configuration for the hackathon template.

Design goals:
- **Config-first**: switch models/vector DB/index/namespace/retrieval knobs via `.env` (no code edits).
- **Azure/OpenAI-compatible**: uses `base_url + api_key + model` as shown in the hackathon sample.
- **Hackathon-safe defaults**: sensible values for chunking and retrieval; easy to override at runtime in Streamlit.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # LLM (Azure/OpenAI-compatible)
    # - OPENAI_BASE_URL: the Azure/OpenAI-compatible endpoint (provided during hackathon)
    # - OPENAI_API_KEY: the API key (provided during hackathon)
    # - OPENAI_CHAT_MODEL: which chat model to use for answering (e.g. DeepSeek-V3)
    openai_base_url: str = "https://genailab.tcs.in"
    openai_api_key: str = "YOUR_HACKATHON_API_KEY_HERE"
    openai_chat_model: str = "azure_ai/genailab-maas-DeepSeek-V3-0324"

    # Embeddings (Azure/OpenAI-compatible)
    # OPENAI_EMBEDDINGS_MODEL controls semantic search quality/latency/cost tradeoffs.
    openai_embeddings_model: str = "azure/genailab-maas-text-embedding-3-large"

    # Pinecone
    # Pinecone is used as the vector DB for semantic search.
    pinecone_api_key: str = "pcsk_65Bxcf_2x4hCVqmdFrX4UvViNYdbakZyc3GMYsxPMVLzSjhz3rL8c6pmeFSTqsgo3kgZvV"
    pinecone_index: str = "hackathon-rag"
    pinecone_host: str = ""
    pinecone_cloud: str = "aws"
    pinecone_region: str = "us-east-1"

    # Domain/corpus routing (Pinecone namespace)
    # Use namespaces to keep corpora separated (e.g., `fssai` vs `iso` vs `internal-sop`).
    rag_namespace: str = "fssai"

    # RAG knobs
    # These affect retrieval quality and citation precision.
    rag_top_k: int = 5
    rag_chunk_size: int = 900
    rag_chunk_overlap: int = 150


def get_settings() -> Settings:
    """Load settings from environment / `.env`."""
    return Settings()

