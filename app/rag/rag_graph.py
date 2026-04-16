from __future__ import annotations

"""
LangGraph-powered RAG pipeline.

This module intentionally keeps the graph small and composable:
- Node 1: retrieve relevant chunks from vector store (Pinecone)
- Node 2: answer using the configured prompt + retrieved context

Why LangGraph:
- Makes the AI workflow explicit and extensible (easy to add more nodes later, e.g., compliance checks, risk scoring).
"""

from dataclasses import dataclass
from typing import Any, Dict, List, TypedDict

from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.vectorstores import VectorStoreRetriever
from langgraph.graph import StateGraph, END

from app.rag.prompt_loader import load_prompt_template


class RagState(TypedDict, total=False):
    question: str
    retrieved_docs: List[Document]
    answer: str


@dataclass(frozen=True)
class RagPrompts:
    answer_prompt: ChatPromptTemplate


def default_prompts() -> RagPrompts:
    # Fallback prompt (used only if no external prompt is provided).
    answer_prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "You are an enterprise assistant. Use the provided context. If insufficient, ask a precise follow-up."),
            ("human", "Question:\n{question}\n\nContext:\n{context}\n\nAnswer:"),
        ]
    )
    return RagPrompts(answer_prompt=answer_prompt)


def prompts_from_file(path: str) -> RagPrompts:
    """Load a prompt file (see `app/rag/prompt_loader.py` for format)."""
    return RagPrompts(answer_prompt=load_prompt_template(path))


def build_rag_graph(*, llm: Any, retriever: VectorStoreRetriever, prompts: RagPrompts | None = None):
    """
    Build and compile the RAG graph.

    Inputs:
    - llm: chat model client (Azure/OpenAI-compatible in this template)
    - retriever: vector-store retriever (Pinecone-backed)
    - prompts: answer prompt (usually loaded from `prompts/*.prompt.txt`)
    """
    prompts = prompts or default_prompts()

    def retrieve_node(state: RagState) -> Dict[str, Any]:
        q = state["question"]
        # `retriever.invoke` returns a list[Document] with metadata.
        docs = retriever.invoke(q)
        return {"retrieved_docs": docs}

    def answer_node(state: RagState) -> Dict[str, Any]:
        docs = state.get("retrieved_docs", [])
        # Include source metadata so citations can be traced.
        context_parts: list[str] = []
        for i, d in enumerate(docs):
            src = d.metadata.get("source", "?")
            context_parts.append(f"[{i+1}] source={src}\n{d.page_content}")
        context = "\n\n".join(context_parts)
        # Prompt consumes `{question}` and `{context}`; the prompt determines output format.
        msg = prompts.answer_prompt.format_messages(question=state["question"], context=context)
        resp = llm.invoke(msg)
        return {"answer": getattr(resp, "content", str(resp))}

    g = StateGraph(RagState)
    g.add_node("retrieve", retrieve_node)
    g.add_node("answer", answer_node)
    g.set_entry_point("retrieve")
    g.add_edge("retrieve", "answer")
    g.add_edge("answer", END)
    return g.compile()

