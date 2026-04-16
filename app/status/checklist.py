from __future__ import annotations

"""
Status / completion reporting for hackathon submissions.

Why this exists:
- Hackathons often require showing progress across multiple deliverables (code, docs, testing, etc.).
- This checklist provides a quick **percentage completion** view that teams can share in demos.

Note: The checklist is intentionally small and editable — adapt it to the final problem statement.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class ChecklistItem:
    area: str
    name: str
    done: bool


def default_checklist() -> list[ChecklistItem]:
    """Default checklist used by the Streamlit Status tab."""
    return [
        ChecklistItem("RAG core", "Streamlit app runs", True),
        ChecklistItem("RAG core", "PDF ingestion → chunk → embed → Pinecone", True),
        ChecklistItem("RAG core", "Semantic search retrieval + citations", True),
        ChecklistItem("RAG core", "Domain namespaces (e.g., fssai)", True),
        ChecklistItem("Config", "Azure-style base_url/api_key/model via .env", True),
        ChecklistItem("Config", "Prompt externalization (swap prompt files)", True),
        ChecklistItem("Config", "Retrieval knobs (TopK/chunk size/overlap)", True),
        ChecklistItem("Enterprise docs", "Problem statement draft captured", True),
        ChecklistItem("Enterprise docs", "Configuration playbook", True),
        ChecklistItem("Enterprise docs", "Flows + AI infusion + sequence diagrams", True),
        ChecklistItem("Deliverables", "Requirements/spec/test/traceability generators", False),
        ChecklistItem("Workflow app", "Deviation + approvals workflow implemented", False),
        ChecklistItem("Testing", "Smoke tests", True),
    ]


def completion_by_area(items: list[ChecklistItem]) -> dict[str, float]:
    """Compute completion % per area."""
    by_area: dict[str, list[ChecklistItem]] = {}
    for it in items:
        by_area.setdefault(it.area, []).append(it)

    pct: dict[str, float] = {}
    for area, arr in by_area.items():
        if not arr:
            pct[area] = 0.0
            continue
        pct[area] = 100.0 * sum(1 for x in arr if x.done) / len(arr)
    return pct


def overall_completion(items: list[ChecklistItem]) -> float:
    """Compute overall completion % across all checklist items."""
    if not items:
        return 0.0
    return 100.0 * sum(1 for x in items if x.done) / len(items)

