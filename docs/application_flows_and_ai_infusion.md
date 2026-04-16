# Application Flows + AI Infusion (Hackathon Deliverable)

This document explains:
- **What we are building**
- **End-to-end process flows**
- **Where AI is infused** (domain-specific tasks)
- Sequence diagrams you can include in submissions

---

## 1) What we are building (high level)

### Core product
An AI-assisted **Deviation / Exception Management** workflow system (request → review → multi-level approval → audit).

### AI capability layer
A **RAG + semantic search** engine over **domain corpora** (e.g., **FSSAI**) to support:
- Policy interpretation
- Evidence-backed answers with citations
- Drafting compliance-friendly justifications and summaries

### Main components (logical)
- **UI**: Streamlit app (fast hackathon demo)
- **AI Orchestration**: LangGraph (retrieve → answer; extendable to multi-step compliance checks)
- **RAG**: chunking + embeddings + Pinecone vector search + citations
- **Configuration**: `.env` + prompt files so you can switch domain/problem quickly

---

## 2) Process flows we are designing

### Flow A — Corpus ingestion (FSSAI / policy docs)
1. User uploads PDFs (FSSAI regs/guidance/circulars)
2. System extracts text
3. System chunks text (configurable)
4. System embeds chunks (configurable embedding model)
5. System upserts to Pinecone under a **namespace** (e.g., `fssai`)

### Flow B — Semantic search + RAG Q&A
1. User asks a question
2. System embeds the query
3. Pinecone returns TopK most similar chunks
4. LangGraph composes a context pack (with source metadata)
5. LLM answers using ONLY context and produces citations

### Flow C — (Extension) Deviation + Approval workflow (from the sample statement)
This is the business workflow that the AI layer supports:
1. Requestor creates deviation (type, plant/line, product/batch, parameter, time window)
2. Submit → required approver chain is determined
3. AI prepares an “AI packet”:
   - justification draft
   - compliance mapping (FSSAI/standards/SOP references)
   - risk score + rationale
   - impact summary (quality/safety/delivery)
4. Approvers review AI packet + evidence → approve/reject/request changes
5. Decision and audit trail persisted

---

## 3) Where AI is infused (domain-specific tasks)

### AI infusion points (practical list)
- **Policy / regulation Q&A with citations** (FSSAI-focused)
- **Deviation justification drafting** using:
  - deviation facts + retrieved FSSAI context + internal SOP context
- **Compliance mapping**:
  - “Which FSSAI clauses/sections are relevant to this deviation?”
- **Risk scoring** (heuristic or model-generated):
  - quality risk, safety risk, regulatory risk, delivery risk
- **Approval summary**:
  - 10–15 line summary for approvers
- **Human-in-the-loop controls**:
  - AI provides recommendation; humans decide; override is logged

---

## 4) Sequence diagrams (Mermaid)

### 4.1 Ingestion sequence (PDF → Pinecone)

```mermaid
sequenceDiagram
  autonumber
  actor User
  participant UI as Streamlit UI
  participant Chunk as Chunker
  participant Emb as Embedding Model
  participant PC as Pinecone Index

  User->>UI: Upload PDF(s) + click Ingest
  UI->>UI: Extract text from PDF
  UI->>Chunk: Split text into chunks (size/overlap)
  Chunk-->>UI: chunks[]
  UI->>Emb: Embed chunks[]
  Emb-->>UI: vectors[]
  UI->>PC: Upsert vectors+metadata into namespace (e.g., fssai)
  PC-->>UI: OK
  UI-->>User: Indexed confirmation
```

### 4.2 RAG Q&A sequence (Semantic search + answer)

```mermaid
sequenceDiagram
  autonumber
  actor User
  participant UI as Streamlit UI
  participant Emb as Embedding Model
  participant PC as Pinecone Index
  participant LG as LangGraph (retrieve→answer)
  participant LLM as Chat LLM

  User->>UI: Ask question
  UI->>LG: invoke(question)
  LG->>Emb: embed(query)
  Emb-->>LG: query_vector
  LG->>PC: similarity_search(namespace, TopK)
  PC-->>LG: docs/chunks + metadata
  LG->>LLM: Prompt(question + context excerpts)
  LLM-->>LG: Answer + citations
  LG-->>UI: answer + retrieved_docs
  UI-->>User: Show answer + retrieved context
```

### 4.3 (Extension) Deviation approval + AI packet

```mermaid
sequenceDiagram
  autonumber
  actor Requestor
  actor Approver
  participant App as Workflow App
  participant LG as LangGraph (AI packet)
  participant PC as Pinecone (FSSAI namespace)
  participant LLM as Chat LLM

  Requestor->>App: Create deviation + submit
  App->>LG: Generate AI packet(deviation facts)
  LG->>PC: Retrieve relevant FSSAI context
  PC-->>LG: Context chunks + citations
  LG->>LLM: Draft justification + risk + impact + citations
  LLM-->>LG: AI packet
  LG-->>App: Store AI packet with deviation
  Approver->>App: Review deviation + AI packet
  Approver->>App: Approve/Reject/Request changes
  App-->>Requestor: Decision + audit trail
```

---

## 5) Config-first patterns (so it’s reusable)

### Azure-style configuration (base_url/api_key/model)
We use the same pattern as the hackathon sample:
- `OPENAI_BASE_URL`
- `OPENAI_API_KEY`
- `OPENAI_CHAT_MODEL`
- `OPENAI_EMBEDDINGS_MODEL`

### Domain switching
Switch corpora by changing:
- `.env`: `RAG_NAMESPACE=fssai` → `RAG_NAMESPACE=iso` / `policies` / etc.
and swapping the prompt file:
- `prompts/fssai_answer.prompt.txt` → another domain prompt

