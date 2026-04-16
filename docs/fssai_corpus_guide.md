# FSSAI Corpus Guide (RAG setup)

This template supports **domain corpora** using Pinecone **namespaces**. For FSSAI-focused problem statements, we use a dedicated namespace (default: `fssai`) so content does not mix with other corpora (e.g., internal SOPs).

---

## What to ingest for “FSSAI RAG”

Typical sources (examples — use what the hackathon provides/permits):
- Regulations / acts / rules (PDFs)
- Notifications / advisories
- Guidance documents / manuals
- Circulars, FAQs

Recommended: keep a local folder like `data/fssai/` with PDFs you are allowed to use.

---

## Where “FSSAI mode” is configured

- `.env`
  - `RAG_NAMESPACE=fssai`
  - `RAG_TOP_K`, `RAG_CHUNK_SIZE`, `RAG_CHUNK_OVERLAP`
  - Model settings:
    - `OPENAI_CHAT_MODEL=...`
    - `OPENAI_EMBEDDINGS_MODEL=...`

---

## How we answer in “FSSAI mode”

The answer prompt is tuned to:
- Prefer **regulation-style** language
- Provide **citations** to retrieved context (source file + chunk references shown in UI)
- If context is insufficient: explicitly state what’s missing and request the needed document/section

If the final hackathon problem is not FSSAI, you usually only change:
- `RAG_NAMESPACE`
- the domain-specific prompt (tone + compliance requirements)

