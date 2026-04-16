from __future__ import annotations

"""
Factories for LLM and Embeddings clients.

Why this exists:
- We want a single place to implement the hackathon's **Azure/OpenAI-compatible** connection pattern
  (`base_url`, `api_key`, `model`), so swapping models is a `.env` change.
- The rest of the app should not care *which* model provider is behind the adapter.
"""

import httpx
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from app.core.settings import Settings


def build_http_client() -> httpx.Client:
    """
    Build an HTTP client used by LangChain providers.

    Note:
    - The hackathon sample code disables TLS verification (`verify=False`).
      We mirror that behavior for compatibility with the provided environment.
    """
    return httpx.Client(verify=False, timeout=60.0)


def build_chat_llm(settings: Settings) -> ChatOpenAI:
    """
    Create the chat LLM client.

    Config is driven by `.env`:
    - OPENAI_BASE_URL
    - OPENAI_API_KEY
    - OPENAI_CHAT_MODEL
    """
    if not settings.openai_base_url or not settings.openai_api_key:
        raise ValueError("Missing OPENAI_BASE_URL / OPENAI_API_KEY in environment.")
    return ChatOpenAI(
        base_url=settings.openai_base_url,
        api_key=settings.openai_api_key,
        model=settings.openai_chat_model,
        http_client=build_http_client(),
        # Keep temperature low for more deterministic, compliance-friendly answers.
        temperature=0.2,
    )


def build_embeddings(settings: Settings) -> OpenAIEmbeddings:
    """
    Create the embeddings client used for semantic search (vectorization).

    Config is driven by `.env`:
    - OPENAI_BASE_URL
    - OPENAI_API_KEY
    - OPENAI_EMBEDDINGS_MODEL
    """
    if not settings.openai_base_url or not settings.openai_api_key:
        raise ValueError("Missing OPENAI_BASE_URL / OPENAI_API_KEY in environment.")
    return OpenAIEmbeddings(
        base_url=settings.openai_base_url,
        api_key=settings.openai_api_key,
        model=settings.openai_embeddings_model,
        http_client=build_http_client(),
    )

