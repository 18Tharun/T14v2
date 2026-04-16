from __future__ import annotations

"""
Pinecone helper utilities.

This file isolates Pinecone-specific concerns:
- creating/connecting to an index
- converting raw text chunks into LangChain `Document` objects with metadata

Rationale:
- keeps Pinecone logic out of Streamlit UI code
- makes it easy to swap vector DB later by changing one module
"""

from dataclasses import dataclass
from typing import Any, Iterable, Mapping

from langchain_core.documents import Document
from langchain_core.vectorstores import VectorStoreRetriever
from langchain_pinecone import PineconeVectorStore

from pinecone import Pinecone, ServerlessSpec

from app.core.settings import Settings


@dataclass(frozen=True)
class PineconeConfig:
    api_key: str
    index_name: str
    host: str = ""
    cloud: str = "aws"
    region: str = "us-east-1"


class PineconeIndexManager:
    """
    Minimal wrapper around Pinecone client.

    - `ensure_index` creates the index if missing (serverless spec by default).
    - `get_index` returns an Index client (via host if provided, else by name).
    """

    def __init__(self, cfg: PineconeConfig):
        if not cfg.api_key:
            raise ValueError("Missing PINECONE_API_KEY.")
        self.cfg = cfg
        self.pc = Pinecone(api_key=cfg.api_key)

    def ensure_index(self, dimension: int, metric: str = "cosine") -> None:
        existing = {idx["name"] for idx in self.pc.list_indexes()}
        if self.cfg.index_name in existing:
            return
        self.pc.create_index(
            name=self.cfg.index_name,
            dimension=dimension,
            metric=metric,
            spec=ServerlessSpec(cloud=self.cfg.cloud, region=self.cfg.region),
        )

    def get_index(self):
        if self.cfg.host:
            return self.pc.Index(host=self.cfg.host)
        return self.pc.Index(self.cfg.index_name)


def to_documents(texts: Iterable[str], source: str, extra_metadata: Mapping[str, Any] | None = None) -> list[Document]:
    """
    Convert text chunks to LangChain Documents.

    Metadata is critical for enterprise UX:
    - `source`: which file this chunk came from (used for citations)
    - additional metadata: `doc_type`, `year`, etc. (used for retrieval filters)
    """
    base = {"source": source}
    if extra_metadata:
        base.update(dict(extra_metadata))
    return [Document(page_content=t, metadata=base) for t in texts]


def build_pinecone_store(settings: Settings) -> PineconeVectorStore:
    """Build and return a PineconeVectorStore instance."""
    # Create PineconeConfig from settings
    config = PineconeConfig(
        api_key=settings.pinecone_api_key,
        index_name=settings.pinecone_index,
        host=settings.pinecone_host,
        cloud=settings.pinecone_cloud,
        region=settings.pinecone_region
    )
    
    # Create index manager and ensure index exists
    manager = PineconeIndexManager(config)
    manager.ensure_index(dimension=1536)  # OpenAI embeddings dimension
    
    # Get index and create vector store
    index = manager.get_index()
    
    # Create embeddings function (we'll pass this to the vector store)
    from app.ai.llm_factory import build_embeddings
    embeddings = build_embeddings(settings)
    
    # Create and return vector store
    vector_store = PineconeVectorStore(
        index=index,
        embedding=embeddings,
        text_key="text"
    )
    
    return vector_store


def build_retriever(vector_store: PineconeVectorStore, top_k: int = 5) -> VectorStoreRetriever:
    """Build and return a retriever from the vector store."""
    return vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": top_k}
    )

