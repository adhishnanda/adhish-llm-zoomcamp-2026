# Module 03 – Orchestration

This module moves beyond notebook-driven experimentation and focuses on **orchestrating LLM applications** as production-style workflows using [Kestra](https://kestra.io), an open-source workflow orchestration platform.

Where Modules 01–02 focused on *what* an LLM pipeline does (RAG, vector search, agentic tool calling), this module focuses on *how it runs*: scheduling, declarative workflow definitions, secrets management, and observability — the operational concerns that turn a notebook prototype into a repeatable system.

## What Orchestration Means Here

In the context of LLM applications, orchestration is the layer that decides **when tasks run, in what order, with what inputs, and how failures/outputs are handled** — independent of the LLM logic itself. Instead of a Python script that calls an API in a linear sequence, an orchestrator like Kestra models the pipeline as a graph of tasks defined in YAML, each with typed inputs/outputs, retries, logging, and secrets injected at runtime.

This module contrasts two orchestration styles:

- **Deterministic, task-based workflows** — the flow author defines the exact sequence of steps (e.g., ingest → embed → retrieve → generate). Predictable, auditable, easy to debug.
- **Flexible AI agents** — the flow author defines a *goal* and a set of *tools*, and the model decides which tools to call, how many times, and when it has enough information to stop. Less predictable, but able to handle open-ended tasks.

Seeing both patterns side by side (flows 1–3 vs. flows 4–6 below) is the core lesson of this module.

## How Kestra Is Used

Kestra runs locally via **Docker Compose** as two containers:

- `kestra_postgres` — backing store for Kestra's metadata, task state, and execution history
- `kestra` — the orchestration engine and web UI (`localhost:8080`), configured with the built-in AI plugin (`io.kestra.plugin.ai`) for LLM completions, RAG, and agents

Flows are defined declaratively in **YAML** and placed in the `flows/` directory. Kestra reads them and exposes each as an executable, versioned workflow with a UI for triggering runs, inspecting logs, and reviewing token usage per task. API keys are never hardcoded in the YAML — they are referenced via Kestra's `{{ secret('...') }}` templating function and injected as environment variables at container startup.

## Flows Implemented

| Flow | Pattern | What it demonstrates |
|---|---|---|
| `1_chat_without_rag.yaml` | Deterministic | Baseline LLM call with no retrieved context, to highlight outdated/generic answers |
| `2_chat_with_rag.yaml` | Deterministic RAG | Ingests documentation into an embedding store, then answers questions grounded in that content |
| `3_rag_with_websearch.yaml` | Deterministic RAG | Replaces static ingestion with a live Tavily web search as the retrieval source |
| `4_simple_agent.yaml` | AI Agent | Chained agent tasks (summarization + rewrite) with configurable inputs and token usage logging |
| `5_web_research_agent.yaml` | AI Agent | Autonomous agent that decides how many web searches to run, synthesizes a report, and saves it to disk |
| `6_multi_agent_research.yaml` | Multi-Agent | A main "analyst" agent delegates web research to a second agent it uses as a tool, then returns structured JSON |

Each flow's YAML includes an inline `description` explaining what it demonstrates and how it compares to neighboring flows.

## What I Learned

- **RAG grounding is visible, not just theoretical** — running flow 1 and flow 2 back-to-back on the same question makes the difference between a hallucinated/generic answer and a grounded, accurate one immediately obvious.
- **Retrieval source is a swappable component** — flows 2 and 3 answer the same question using a static embedding store vs. a live web search, showing that "RAG" is a pattern, not a single implementation.
- **Agents trade predictability for flexibility** — flows 4–6 show a spectrum from a fixed agent chain to a fully autonomous, tool-using agent to a multi-agent delegation setup. More autonomy means less control over cost and execution path.
- **Token usage is a first-class metric, not an afterthought** — logging `tokenUsage.inputTokenCount` / `outputTokenCount` / `totalTokenCount` per task makes cost tracking part of the workflow itself, not a separate analysis step.
- **Secrets belong in the orchestrator, not the workflow file** — Kestra's `secret()` function keeps YAML flows shareable and versionable without ever exposing credentials.

## Technologies Used

- [Kestra](https://kestra.io) (workflow orchestration engine)
- Docker & Docker Compose
- PostgreSQL (Kestra's backing metadata store)
- YAML (declarative flow definitions)
- Google Gemini API (`gemini-2.5-flash`, `gemini-embedding-001`)
- OpenAI API (`gpt-5-mini`)
- Tavily API (web search retrieval)
- Kestra AI plugin (`io.kestra.plugin.ai`) — chat completion, RAG, and agent task types

## Running This Module Locally

> **Prerequisites:** Docker and Docker Compose installed.

1. In `module-03-orchestration/`, create a `.env` file (this file is git-ignored and must never be committed) with your own API keys:

   ```env
   SECRET_GEMINI_API_KEY=your_gemini_key_here
   SECRET_OPENAI_API_KEY=your_openai_key_here
   SECRET_TAVILY_API_KEY=your_tavily_key_here
   ```

2. Start the stack:

   ```bash
   docker compose up -d
   ```

3. Open the Kestra UI at [http://localhost:8080](http://localhost:8080) and log in with the credentials configured in `docker-compose.yml`.

4. Import or point Kestra at the `flows/` directory, then trigger any flow (e.g. `1_chat_without_rag`) from the UI and inspect the execution logs, outputs, and token usage.

5. When finished:

   ```bash
   docker compose down
   ```

### ⚠️ Secrets

All API keys (Gemini, OpenAI, Tavily) are supplied exclusively through environment variables loaded from a local `.env` file and referenced in flows via `{{ secret('...') }}`. **No API key is committed to this repository.** If you fork or clone this module, you must supply your own `.env` file before running `docker compose up`.
