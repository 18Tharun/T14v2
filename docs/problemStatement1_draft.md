# Hackathon Environment + Sample Problem Statement (Draft)

> **Purpose of this document**
> - Captures the **work setup environment** that will be provided during the hackathon.
> - Captures a **sample problem statement** (not final) and the **deliverables** expected.
> - This is intended to guide building a **highly configurable, reusable solution template** (minimal changes needed when the final problem statement arrives).

---

## Timebox

- **Duration**: 5 hours

---

## 13.2 Preinstalled Software List

- Python
- Apache Open Office
- Microsoft VS Code
- Ollama
- Tesseract OCR

---

## 13.3 Preinstalled Local SLMs List

- Llama-3.2-3b-it (SLM – Chat Model)
- Gemma-3-4b-it (SLM – Chat Model)
- Qwen-2.5.1-coder-it (SLM – Chat Model)
- Deepseek-r1 (SLM – Reasoning Model)
- Gte-large (SLM – Embedding Model)

---

## 13.4 Python Setup (VS Code)

- Install the Python extension for VS Code.
- Set interpreter:
  - Click the Python version shown at bottom-right in VS Code.
  - Select **Python 3.12.8 – Global**.
- Validate installed packages (example):
  - Run `pip freeze` in VS Code terminal.

---

## 13.5 List of Currently Available Models

### Azure OpenAI / Azure-hosted models

- `azure/genailab-maas-gpt-35-turbo`
- `azure/genailab-maas-gpt-4o`
- `azure/genailab-maas-gpt-4o-mini`
- `azure/genailab-maas-text-embedding-3-large`
- `azure/genailab-maas-whisper`

### Azure AI hosted models

- `azure_ai/genailab-maas-DeepSeek-R1`
- `azure_ai/genailab-maas-DeepSeek-V3-0324`
- `azure_ai/genailab-maas-Llama-3.2-90B-Vision-Instruct`
- `azure_ai/genailab-maas-Llama-3.3-70B-Instruct`
- `azure_ai/genailab-maas-Llama-4-Maverick-17B-128E-Instruct-FP8`
- `azure_ai/genailab-maas-Phi-3.5-vision-instruct`
- `azure_ai/genailab-maas-Phi-4-reasoning`

---

## 13.6 Instructions About Hackathon Shared Folder

- A shared folder is created in `genailab-maas-hackathon/Hackathon`.
- Region-specific folders exist within `Hackathon`.
- Use region-specific folders to keep important source code.
- Do not treat the file share as a local drive; do regular work on local drive.
- Copy only important source code to the file share.
  - Avoid copying unnecessary files (e.g., Python environments).
- Location AI SPOC is responsible for copying required files from local to file share.
- Only top-performing teams’ data will be backed up to archive file share.
- Do not copy/create any files/folders in the root folder.

---

## 13.7 Sample Code — Test the Environment

> Notes:
> - The `api_key` will be provided during the event.
> - The key is for hackathon purposes only and should not be used for unauthorized purposes.

```python
!pip install langchain-openai

from langchain_openai import ChatOpenAI
import httpx

client = httpx.Client(verify=False)

llm = ChatOpenAI(
    base_url="XXXXXXXXXXXXXXX",
    model="azure_ai/genailab-maas-DeepSeek-V3-0324",
    api_key="XXXXXXXXXXX",
    http_client=client,
)

response = llm.invoke("Hi")
print(response)
```

- Expected: a welcome message from the LLM

---

## 13.8 Sample Code — RAG Application (PDF Summarizer)

> Note: This is a sample RAG reference. The hackathon instructions later mention **avoiding Streamlit/Gradio for the UI** in the final submission.

```python
import streamlit as st
from pdfminer.high_level import extract_text
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain.chains import RetrievalQA
import tempfile
import httpx

client = httpx.Client(verify=False)

# LLM and Embedding setup
llm = ChatOpenAI(
    base_url="xxxxxxxxxxxx",
    model="azure_ai/genailab-maas-DeepSeek-V3-0324",
    api_key="YOUR KEY",
    http_client=client,
)

embedding_model = OpenAIEmbeddings(
    base_url="xxxxxxxxxxxxx",
    model="azure/genailab-maas-text-embedding-3-large",
    api_key="YOUR KEY",
    http_client=client,
)

st.set_page_config(page_title="RAG PDF Summarizer")
st.title("RAG-powered PDF Summarizer")

upload_file = st.file_uploader("Upload a PDF", type="pdf")

if upload_file:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
        temp_file.write(upload_file.read())
        temp_file_path = temp_file.name

    # Step 1: Extract text
    raw_text = extract_text(temp_file_path)

    # Step 2: Chunking
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = text_splitter.split_text(raw_text)

    # Step 3: Embed and store in Chroma
    with st.spinner("Indexing document..."):
        vectordb = Chroma.from_texts(chunks, embedding_model, persist_directory="./chroma_index")
        vectordb.persist()

    # Step 4: RAG QA Chain
    retriever = vectordb.as_retriever(search_type="similarity", search_kwargs={"k": 5})
    rag_chain = RetrievalQA.from_chain_type(
        llm=llm,
        retriever=retriever,
        return_source_documents=True,
    )

    # Step 5: Ask summarization prompt
    summary_prompt = "Please summarize this document based on the key topics:"
    with st.spinner("Running RAG summarization..."):
        result = rag_chain.invoke(summary_prompt)

    st.subheader("Summary")
    st.write(result)
```

---

## Evaluation Criteria (Very Important)

The evaluation focuses on **quality of each deliverable** and not only whether software “works”.
Primary consideration is the **effectiveness of AI tools/agents integrated across the SDLC** (analysis, design, development, testing, documentation).

- Deliverables should be **comprehensive**, **professional**, and show **clear completion**.
- Use AI tools to review deliverables before finalizing.
- Maintain a comprehensive record of prompts used for deliverables (ensure tool prompt history is accessible).

### Key Areas of Assessment

- **Comprehensive Application of AI**: AI usage must be demonstrated for all required outcomes across SDLC.
- **Impactful Implementation**: show how AI positively influenced each stage.
- **Deliverable Quality and Completeness**: thorough, high-quality, complete.
- **Innovative Approach**: e.g., a Functional Spec in **HTML** instead of Word is considered innovative.

---

## Indicative List of Tools (Allowed/Examples)

### AI App & Workflow Builders

- Lovable AI (Free tier)
- Bolt.new (Free credits)
- Replit (Free tier with AI features)
- Vercel v0 (Free tier)

### LLM & Agent Development Platforms

- Google AI Studio (Gemini)
- OpenAI Playground (Free credits)
- Azure AI Studio (Free tier)
- Hugging Face Spaces
- LangChain (Open source)
- LlamaIndex (Open source)
- CrewAI (Open source)
- AutoGen (Open source)

### AI Coding & Code-Quality Agents

- Codeium (Free)
- Cursor (Free tier)
- Continue.dev (Open source)
- Semgrep (Free tier)
- SonarQube Community Edition
- ChatGPT (Free)
- Claude (Free tier)

### AI for Requirements, Documentation & Analysis

- Notion AI (Limited free usage)
- Obsidian + community AI plugins

### AI for UI / UX & Wireframe Design

- Lovable AI (Free tier) (explicitly included)
- Uizard (Free tier)
- Figma (Free tier with AI features)
- Penpot (Open source)
- Diagrams.net (Draw.io AI)
- Whimsical (Free tier)

### AI for Testing & QA

- Postman AI (Free tier)
- Playwright + AI plugins
- Selenium IDE + AI extensions
- OpenTest (Open source)

### AI for Architecture, Data Modeling & Diagrams

- DBdiagram.io (Free tier)
- Creately AI (Free tier)
- PlantUML (AI-assisted via prompts)

### AI Agent UI / Demo Frameworks

- Streamlit (Open source)
- Gradio (Open source)
- Chainlit (Open source)

### AI Search & Research

- Perplexity AI (Free)
- Phind (Free)
- You.com (Free AI modes)

### Local / Open-Source Models & Runtimes

- Ollama
- LM Studio
- Mistral (Open models)
- Groq (Free tier)

### SPEC Generation

- SpecGPT
- OpenAI GPT-4 (prompted for requirement/spec generation)
- Notion AI (automated documentation/spec drafting)
- Jira (AI plugins for converting user stories to specs)
- Confluence (integrated AI tools for technical documentation)
- GitHub Copilot (generating code-ready specifications)
- Mintlify (AI-powered spec + docs)
- DocuWriter.ai (automated technical spec writing)

---

## Sample Use Case

### AI-Assisted Manufacturing Quality Deviation & Approval Workflow

**User roles**: Plant Operations Manager, Quality Head, Production Supervisor, Supply Chain Lead, Engineering Lead, Compliance Officer.

**Goal**: Initiate and manage manufacturing deviations/operational exceptions such as:

- Process parameter deviations
- Machine calibration overrides
- Temporary quality tolerance relaxations
- Supplier material usage exceptions
- Maintenance deferrals
- Production re-routing or batch release holds

**Through**: a controlled, multi-level approval workflow involving Production, QA, Engineering, Supply Chain, EHS, and Regulatory/Compliance teams.

**So that**:

- Production continuity and customer commitments are maintained
- Product quality, safety, and regulatory compliance are not compromised
- Every deviation is reviewed, approved, time-bound, and fully auditable

**AI assists by**:

- Generating deviation justifications using historical production and quality data
- Mapping deviations to SOPs, ISO/IATF standards, and regulatory requirements
- Predicting quality, safety, and delivery risks
- Summarizing impact analysis for faster approvals

---

## Deliverables (Production-Level Quality Expected)

1. **Functional requirements document (or user story set)** covering:
   - Business objectives and scope
   - Actors and roles (requestors, approvers, reviewers, AI agents)
   - Deviation types and triggers
   - Workflow states, transitions, approvals, escalation rules
   - AI-assisted capabilities (recommendations, risk scoring, policy interpretation, explanation/justification)
   - Decision overrides and human-in-the-loop controls
   - Input/output data elements, validation rules
   - Auditability and traceability
   - Exceptions/fallbacks
   - Integrations, notifications, SLAs
   - Security/access controls, compliance constraints
   - Reporting/analytics
   - Requirements must be unambiguous, testable, mapped to business outcomes
2. **SPECS & DSL**: Markdown language or YAML for each user story component (to be converted to code)
3. **Application + technical architecture diagrams**
4. **Database design / data models**:
   - No JSON input of data
   - Use any RDBMS
   - Include logical model, physical model, ER diagram
5. **Software code & working software**
6. **Functional test scripts** in CSV or Excel
7. **Traceability matrix** in CSV or Excel
8. **End-user manual**: screens + help guide

---

## General Instructions

- Use AI tools or build your own AI agents (BYOAA) to develop the software and deliverables.
- **Selection of tools**: choose suitable AI tools/frameworks for each phase; custom agents should be scalable/maintainable.
  - Additional weightage if the team builds their own AI agent to create deliverables.
- **Quality standards**: follow coding standards/best practices; consistent design patterns, code reviews, automated testing.
- **Integration**: ensure components integrate cleanly into overall architecture.
- **Testing**: include comprehensive functional and non-functional scenarios.
- **Documentation**: keep architecture diagrams, data models, and manuals updated.
- **User Experience**: prioritize user-centric UI/UX.
  - **Avoid Streamlit or Gradio for the user interface**.

