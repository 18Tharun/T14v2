# Configuration Playbook (What to change per final problem statement)

This doc is your **hackathon-time cheat sheet**: when the final problem statement changes, you should mostly change **config + prompts**, not core code.

---

## 1) Model configuration (Chat LLM)

### What we used (default)
- **Chat model**: `azure_ai/genailab-maas-DeepSeek-V3-0324`

### Why this default
- Works well for **general RAG Q&A**, summarization, and structured outputs.
- Good latency/cost tradeoff compared with the largest models.

### When to change it
- **Heavier reasoning / compliance decisions**: switch to a reasoning model like `azure_ai/genailab-maas-DeepSeek-R1` or `azure_ai/genailab-maas-Phi-4-reasoning`.
- **Need fastest responses** (many users, short Q&A): switch to `azure/genailab-maas-gpt-4o-mini`.
- **Need highest answer quality** (few calls, high stakes): switch to `azure/genailab-maas-gpt-4o`.
- **Need vision** (images/PDF scans/screenshots): switch to a vision model like `azure_ai/genailab-maas-Phi-3.5-vision-instruct` or `azure_ai/genailab-maas-Llama-3.2-90B-Vision-Instruct`.

### Where to change
- `.env`:
  - `OPENAI_CHAT_MODEL=...`

---

## 2) Embeddings configuration (Semantic search quality)

### What we used (default)
- **Embedding model**: `azure/genailab-maas-text-embedding-3-large`

### Why this default
- Strong general-purpose semantic retrieval quality.
- Stable and widely used; good for SOP/policy/regulatory corpora.

### When to change it
- **Offline / no cloud key**: use the preinstalled local embedding model `gte-large` (if available via local runtime).
- **Domain-specific retrieval**:
  - If retrieval misses key terms (e.g., engineering specs), consider:
    - changing chunking + overlap first (often fixes it)
    - raising `Top K`
    - adding a reranker (advanced)

### Where to change
- `.env`:
  - `OPENAI_EMBEDDINGS_MODEL=...`

---

## 3) Chunking configuration (Recall vs precision)

### What we used (default)
- `RAG_CHUNK_SIZE=900`
- `RAG_CHUNK_OVERLAP=150`

### Why this default
- Policy/SOP documents usually have paragraphs and sections; this size keeps enough context while still retrieving precisely.

### When to change it
- **Short structured docs** (tables, bullet lists): reduce chunk size to 400–700.
- **Long narrative docs** (reports): increase chunk size to 1200–1800.
- **Missed cross-sentence facts**: increase overlap to 200–300.

### Where to change
- `.env`:
  - `RAG_CHUNK_SIZE`, `RAG_CHUNK_OVERLAP`
- Or Streamlit sidebar at runtime.

---

## 4) Retrieval configuration (Semantic search behavior)

### What we used (default)
- Similarity retrieval with `Top K = 5`

### Why this default
- Enough recall for typical RAG Q&A without overloading the LLM with too much context.

### When to change it
- **Answers are missing details**: increase `Top K` (e.g., 8–12).
- **Answers are noisy / irrelevant**: decrease `Top K` or reduce chunk size.
- **Need diversity** (multiple perspectives): switch to MMR retrieval (optional enhancement).

### Where to change
- `.env`: `RAG_TOP_K`
- Streamlit sidebar at runtime.

---

## 5) Vector database configuration (Pinecone)

### What we used (default)
- Pinecone index `PINECONE_INDEX=hackathon-rag`
- Metric: cosine

### Why Pinecone
- Enterprise-friendly managed vector DB, scalable, fast semantic search.
- Works for hackathon and production-grade storyline.

### When to change it
- **If Pinecone isn’t available**: switch to a local DB (Chroma/FAISS). (We can add a storage adapter if needed.)
- **Need multiple corpora**: use namespaces (e.g., `namespace=sops`, `namespace=regulations`).

### Where to change
- `.env`:
  - `PINECONE_API_KEY`, `PINECONE_INDEX`
  - Use either:
    - `PINECONE_HOST` (if provided), OR
    - `PINECONE_CLOUD` + `PINECONE_REGION` for serverless index creation

---

## 6) Prompting + policy behavior (Most common hackathon-time edits)

### What to change most often
- System prompt and output format:
  - compliance tone vs friendly assistant
  - strict citations required vs optional
  - structured JSON/YAML outputs vs plain text

### Why prompts are a “primary knob”
- Final problem statements usually change **outputs** and **constraints** more than core retrieval mechanics.

### Where to change
- `app/rag/rag_graph.py` (we’ll factor prompts into files next if you want maximum hackathon-time agility).

---

## 7) Typical “final problem statement” patterns and the knobs to touch

- **“Summarize documents”**:
  - increase chunk size; keep TopK moderate; add a summarization prompt template.
- **“Answer with citations and compliance mapping”**:
  - enforce citation formatting; raise TopK; consider smaller chunks for better pinpoint citations.
- **“Classify / route tickets / approvals”**:
  - add a LangGraph node for classification and routing; use reasoning model if needed.
- **“Vision input (images/scans)”**:
  - switch to vision model; add OCR (Tesseract) preprocessing; embed extracted text.

