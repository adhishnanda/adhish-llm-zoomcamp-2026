# LLM Zoomcamp 2026

This repository contains my work, experiments, notes, and homework completed as part of the **LLM Zoomcamp 2026** by DataTalksClub.

The goal of this course is to gain hands-on experience in building production-ready LLM applications, Retrieval-Augmented Generation (RAG) systems, Agentic AI workflows, Vector Search, Evaluation, Fine-tuning, and AI Engineering best practices.

---

## Progress

| Module | Status |
|---------|:------:|
| ✅ Module 01 – Agentic RAG | Completed |
| ✅ Module 02 – Vector Search | Completed |
| ✅ Module 03 – Orchestration | Completed |
| ✅ Module 04 – Evaluation | Completed |
| ✅ Module 05 – Monitoring | Completed |
| ✅ Module 06 – Best Practices | Completed |

---

# Module 01 – Agentic RAG

This module introduces Retrieval-Augmented Generation (RAG) and extends it into Agentic RAG using tool calling.

## Topics Covered

- Retrieval-Augmented Generation (RAG)
- Document Indexing
- Semantic Search
- Context Construction
- Chunking
- Token Usage Analysis
- Function Calling
- Agentic Loops
- Tool Calling with ToyAIKit

## Contents

### Homework 1

Implemented:

- Basic RAG pipeline
- Search and retrieval using MinSearch
- Context generation
- Chunked document retrieval
- Agentic RAG
- Search tool integration
- Token usage analysis

---

# Module 02 – Vector Search

This module focuses on semantic search using dense vector embeddings and compares different retrieval strategies.

## Topics Covered

- ONNX Embeddings
- Cosine Similarity
- Document Chunking
- Vector Search
- SQLite Vector Search
- PGVector
- Hybrid Search
- Reciprocal Rank Fusion (RRF)

## Contents

### Homework 2

Implemented:

- Query embedding generation using the ONNX Embedder
- Cosine similarity computation
- Document chunking and batch embeddings
- Manual vector search using NumPy
- Vector search using MinSearch
- Keyword search using MinSearch
- Comparison of text search vs vector search
- Hybrid search using Reciprocal Rank Fusion (RRF)

### Additional Experiments

- In-memory Vector Search
- SQLite-based Vector Search
- Persistent Vector Search
- PGVector implementation

---

# Module 03 – Orchestration

This module orchestrates LLM workflows as production-style pipelines using **Kestra**, running locally via Docker Compose. It moves beyond notebook scripts into declarative, YAML-defined flows with secrets management and token usage monitoring.

## Topics Covered

- Workflow Orchestration
- Kestra
- Docker Compose
- YAML-based Workflows
- AI Agents
- RAG Workflows
- Web Search Integration (Tavily)
- Token Usage Monitoring
- Deterministic Workflows vs. Flexible AI Agents
- Secrets Management via Environment Variables

## Contents

### Homework 3

Implemented six Kestra flows:

- Baseline LLM chat without RAG (to highlight hallucination/staleness)
- RAG with static document ingestion and an embedding store
- RAG with live web search retrieval (Tavily)
- A simple multi-step AI agent with token usage logging
- An autonomous web research agent that decides its own search strategy
- A multi-agent system where one agent delegates research to another

See [`module-03-orchestration/README.md`](module-03-orchestration/README.md) for full details, architecture notes, and setup instructions.

---

# Module 04 – Evaluation

This module moves from building RAG and agentic systems to evaluating them, using offline evaluation techniques for both retrieval and generation quality.

## Topics Covered

- Ground Truth Generation
- Search Evaluation (Hit Rate, MRR)
- Text vs. Vector vs. Hybrid Search (Reciprocal Rank Fusion)
- Search Parameter Tuning
- RAG Answer Evaluation (A -> Q -> A')
- LLM-as-a-Judge
- Agent Evaluation (answer + tool-call trajectory)

## Contents

### Homework 4

Implemented:

- Ground-truth question generation from FAQ records with token usage tracking
- Text, vector, and hybrid (RRF) search over course lesson chunks
- Hit Rate and MRR evaluation of each retrieval strategy
- Hybrid search tuning by sweeping the RRF `k` parameter
- Full RAG pipeline evaluation using an LLM judge with structured scoring
- Tool-calling agent evaluation, judging both final answers and tool-call trajectories

See [`module-04-evaluation/README.md`](module-04-evaluation/README.md) for full details.

---

# Module 05 – Monitoring

This module adds observability to a deployed RAG application: a Streamlit chat assistant backed by PostgreSQL for conversation/feedback logging, a monitoring dashboard, and an OpenTelemetry tracing homework that instruments the RAG pipeline and analyzes traces stored in SQLite.

## Topics Covered

- LLM Call Logging (prompt, tokens, cost, response time)
- PostgreSQL as a Conversation/Feedback Store
- User Feedback (thumbs up/down) and LLM-as-a-Judge Relevance Scoring
- Streamlit Monitoring Dashboard (aggregate stats, cost/latency over time, feedback distribution)
- Docker Compose Stack (Postgres, Grafana, Streamlit)
- OpenTelemetry Tracing (spans, attributes, exporters)
- Console and SQLite Span Exporters
- Querying Collected Traces with SQL

## Contents

### Course Assistant App

Implemented:

- A `RAGBase` pipeline over the DataTalks.Club FAQ dataset, instrumented with an `RAGWithMetrics` subclass that records prompt/completion tokens, cost, and response time per call
- A Streamlit chat app (`app.py`) that answers questions, saves each conversation to PostgreSQL, collects thumbs up/down feedback, and scores answer relevance with an LLM judge
- A Streamlit dashboard (`dashboard.py`) showing total conversations, average cost/response time/tokens, cost and latency over time, recent conversations, judge relevance distribution, and user feedback counts
- A `generate_data.py` script that simulates a live stream of conversations/feedback for testing the dashboard
- A Docker Compose stack running PostgreSQL, Grafana, and the containerized Streamlit app

### Homework 5 – OpenTelemetry Tracing

Implemented:

- Instrumented the RAG pipeline (`search` -> `llm` -> `rag`) with OpenTelemetry spans, first exporting to the console and then to a custom SQLite span exporter
- Recorded per-span attributes (`input_tokens`, `output_tokens`, `cost`) on the `llm` span
- Queried the resulting `traces.db` to compute total duration per span type and the variation in input tokens across repeated runs of the same query

See [`module-05-monitoring/README.md`](module-05-monitoring/README.md) for full details, and [`module-05-monitoring/llm-zoomcamp-hw5/README.md`](module-05-monitoring/llm-zoomcamp-hw5/README.md) for the homework writeup and results.

---

# Module 06 – Best Practices

This module is a reading/conceptual module (no homework or code submitted) covering techniques that improve RAG retrieval quality: hybrid search (merging vector and keyword search in Elasticsearch), document reranking with Reciprocal Rank Fusion, and equivalent implementations in LangChain.

See the [official course materials](https://github.com/DataTalksClub/llm-zoomcamp/tree/main/06-best-practices) for the lessons, notebooks, and reference guide.

---

## Repository Structure

```text
LLM_Zoomcamp_2026/
│
├── module-01-agentic-rag/
│
├── module-02-vector-search/
│   ├── llm-zoomcamp-hw2/
│   ├── vector_search.ipynb
│   ├── vector_search_sqlite.ipynb
│   ├── vector_search_pgvector.ipynb
│   ├── vector_search_persistent.ipynb
│   └── README.md
│
├── module-03-orchestration/
│   ├── flows/
│   ├── docker-compose.yml
│   └── README.md
│
├── module-04-evaluation/
│   ├── evaluation.ipynb
│   ├── Homework04.ipynb
│   ├── rag_agent_evaluation.ipynb
│   └── README.md
│
├── module-05-monitoring/
│   ├── app.py
│   ├── dashboard.py
│   ├── assistant.py
│   ├── metrics.py
│   ├── ingest.py
│   ├── judge.py
│   ├── db_init.py / db_save.py / db_query.py / db_feedback.py
│   ├── generate_data.py
│   ├── docker-compose.yaml
│   ├── Dockerfile
│   ├── Makefile
│   ├── llm-zoomcamp-hw5/
│   │   ├── starter.py
│   │   ├── openTL.py
│   │   ├── sqlite_tracing.py
│   │   ├── q5_q6.py
│   │   └── README.md
│   └── README.md
│
└── README.md
```

---

## Technologies Used

- Python
- NumPy
- ONNX Runtime
- OpenAI API
- Google Gemini API
- Tavily API
- MinSearch
- GitSource
- ToyAIKit
- SQLite
- PostgreSQL (PGVector)
- Kestra
- Streamlit
- PostgreSQL
- Grafana
- OpenTelemetry
- Docker & Docker Compose
- Jupyter Notebook
- UV Package Manager
- VS Code

---

## Learning Outcomes

Through this course I am developing practical skills in:

- Retrieval-Augmented Generation (RAG)
- Agentic AI Systems
- Vector Search
- Hybrid Search
- Tool Calling
- Semantic Retrieval
- Workflow Orchestration
- LLM Evaluation
- LLM Observability & Monitoring
- AI Engineering
- Production-ready LLM Applications

---

## Author

**Adhish Nanda**

MSc Data Science • Berlin, Germany

Interested in:

- Artificial Intelligence
- Machine Learning
- LLM Engineering
- Retrieval-Augmented Generation (RAG)
- Agentic AI
- Data Science