# Configurable Options Catalog (Pinecone, Retrieval, Models, Embeddings)

This document lists **all configuration options** available in this template and explains **when to use what** depending on the final problem statement.

---

## 1) Pinecone configuration options

### 1.1 Index “type” (deployment)

Pinecone commonly comes in two operational flavors (what you choose depends on what the hackathon provides):

- **Serverless index**
  - **Use when**: you want the simplest managed setup; quick to create; good default for hackathons.
  - **Example scenario**: “Build a semantic search + RAG assistant for regulatory PDFs in 5 hours.”
  - **Template support**: yes (via `PINECONE_CLOUD` + `PINECONE_REGION`).

- **Dedicated / pod-based index**
  - **Use when**: you need predictable performance at scale, stricter control, or org policy mandates it.
  - **Example scenario**: “Enterprise production environment with high sustained QPS and strict performance SLO.”
  - **Template support**: connect via `PINECONE_HOST` or `PINECONE_INDEX` (depends on what credentials you receive).

> In this template, you don’t hardcode “serverless vs pod” in code. You configure it using either:
> - `PINECONE_HOST` (if provided) **or**
> - `PINECONE_CLOUD` + `PINECONE_REGION` for serverless creation.

---

### 1.2 Index metric (similarity metric)

Common choices:
- **cosine** (default in this template)
  - **Use when**: embeddings are normalized or behave well with cosine (most modern embedding models).
  - **Good for**: general semantic search in docs.
- **dotproduct**
  - **Use when**: your embedding model is optimized for dot product / inner product similarity.
- **euclidean**
  - **Use when**: you have specific distance-based needs (less common for text RAG).

**Template today**: uses `cosine` by default when creating a new index.

---

### 1.3 Dense vs sparse vs hybrid retrieval (indexing strategy)

Depending on the Pinecone features you are allowed to use and the type of corpus, you can choose:

- **Dense-only (semantic search)** (what we implement now)
  - **Use when**: questions are phrased differently from documents; you need semantic recall.
  - **Example** (FSSAI): “What are labeling requirements for allergens?” even if the exact phrase differs.
  - **Pros**: strong semantic matches.
  - **Cons**: can miss exact legal phrasing unless chunking/filtering is good.

- **Sparse-only (keyword/BM25-style)**
  - **Use when**: exact term matching is critical (IDs, clause numbers, very specific phrases).
  - **Example**: “Section 2.3.1 of regulation X” or “Form A-17”.
  - **Pros**: excellent exact-match.
  - **Cons**: weaker paraphrase handling.

- **Hybrid (dense + sparse)**
  - **Use when**: you need both semantic understanding **and** exact term recall (common for legal/compliance).
  - **Example** (FSSAI): user asks paraphrased questions, but you also want clause-number precision.
  - **Pros**: best of both worlds.
  - **Cons**: slightly more setup and tuning.

**Template status**:
- Implemented: **dense semantic search** via embeddings.
- Extensible: we can add hybrid retrieval if the hackathon environment supports it.

---

### 1.4 Namespaces (corpus separation)

- **What it is**: logical separation within the same index.
- **Use when**:
  - You want separate corpora (FSSAI vs internal SOP vs ISO)
  - You want separate tenants/projects
- **Example**:
  - `RAG_NAMESPACE=fssai`
  - `RAG_NAMESPACE=iso`

**Where to set**:
- `.env`: `RAG_NAMESPACE`
- Streamlit sidebar: “Corpus namespace”

---

### 1.5 Metadata and filtering (precision tuning)

We support tagging chunks with metadata during ingestion and filtering during retrieval.

- **Metadata fields implemented**:
  - `source` (PDF filename)
  - `doc_type` (e.g., regulation/guidance/circular/faq)
  - `year` (e.g., 2023)

- **Use cases**:
  - Restrict answers to a specific doc type (“only regulations, not FAQs”)
  - Restrict to a time window/year when rules change

**Example**:
- Ingest with `doc_type=regulation`, `year=2022`
- Query with filter:
  - doc_type == regulation AND year == 2022

**Where to set**:
- Streamlit sidebar (doc_type/year)

---

## 2) Retrieval (RAG) configuration options

### 2.1 TopK
- **Config**: `RAG_TOP_K` (and sidebar “Top K”)
- **Use**:
  - Increase TopK (8–12) if answers miss relevant clauses.
  - Decrease TopK (3–5) if answers are noisy.

### 2.2 Chunk size and overlap
- **Config**: `RAG_CHUNK_SIZE`, `RAG_CHUNK_OVERLAP` (and sidebar)
- **Use**:
  - Smaller chunks (400–700): better pinpoint citation precision (legal clauses, short rules).
  - Larger chunks (1200–1800): better narrative comprehension (reports, manuals).
  - Higher overlap (200–300): helps when key facts span boundaries.

### 2.3 Prompt selection (domain behavior)
- **Config**: prompt file picker in UI
- **Files**:
  - `prompts/fssai_answer.prompt.txt` (compliance tone + citation requirement)
  - `prompts/generic_answer.prompt.txt` (general enterprise tone)
- **Use**:
  - Switch prompts when final statement changes output format requirements (citations/structure/tone).

---

## 3) Embedding model configuration (semantic search quality)

### 3.1 What we used (default)
- **`azure/genailab-maas-text-embedding-3-large`**

### 3.2 Why it’s a good default
- Strong general-purpose semantic search
- Good for policy/regulation corpora where paraphrasing happens

### 3.3 When to switch embedding model (decision guide)

- **If you must run offline / no cloud key**:
  - Use local embedding model **`gte-large`** (if your runtime supports it).
  - Typical use: unreliable network, restrictions, or latency constraints.

- **If retrieval feels “too fuzzy” (missing exact legal terms)**:
  - First adjust chunking + filters + TopK (often fixes it).
  - If still weak, consider adding hybrid search (dense + sparse) rather than changing embeddings first.

---

## 4) Chat model configuration (answering quality vs speed)

### Current default
- `OPENAI_CHAT_MODEL=azure_ai/genailab-maas-DeepSeek-V3-0324`

### When to switch models
- **Highest quality / best writing**: `azure/genailab-maas-gpt-4o`
- **Fast + cheaper**: `azure/genailab-maas-gpt-4o-mini`
- **Deep reasoning / compliance decision support**:
  - `azure_ai/genailab-maas-DeepSeek-R1`
  - `azure_ai/genailab-maas-Phi-4-reasoning`
- **Vision / scanned docs**:
  - `azure_ai/genailab-maas-Phi-3.5-vision-instruct`
  - `azure_ai/genailab-maas-Llama-3.2-90B-Vision-Instruct`

---

## 5) “Problem statement pattern → recommended preset” (examples)

### A) “Regulatory Q&A with citations (FSSAI/ISO)”
- Namespace: `fssai`
- Prompt: `prompts/fssai_answer.prompt.txt`
- Chunk: 500–900, overlap 150–250
- TopK: 6–10
- Filters: `doc_type=regulation`, optionally `year=...`
- Model: reasoning model if questions require interpretation, otherwise standard chat model

### B) “Summarize long documents”
- Chunk: 1200–1800
- TopK: 3–6
- Prompt: create a summarization prompt file (new prompt)
- Model: stronger model if summaries must be executive-quality

### C) “Exact clause lookup / many IDs / codes”
- Consider sparse/hybrid retrieval (if available)
- Chunk smaller (300–600)
- Enforce filters and metadata for doc family/version

---

## 6) Where each option is configured (single view)

- **`.env`**
  - `OPENAI_BASE_URL`, `OPENAI_API_KEY`
  - `OPENAI_CHAT_MODEL`, `OPENAI_EMBEDDINGS_MODEL`
  - `PINECONE_API_KEY`, `PINECONE_INDEX`, `PINECONE_HOST`, `PINECONE_CLOUD`, `PINECONE_REGION`
  - `RAG_NAMESPACE`, `RAG_TOP_K`, `RAG_CHUNK_SIZE`, `RAG_CHUNK_OVERLAP`
- **Streamlit sidebar (runtime override)**
  - namespace, prompt file, TopK, chunking, doc_type/year tags + filters

