# Module 05 – Monitoring

This module adds observability to a deployed RAG application. It covers two complementary approaches to monitoring an LLM system: application-level metrics and feedback logged to a database and surfaced on a dashboard, and distributed tracing of the RAG pipeline with OpenTelemetry.

## Topics Covered

- LLM Call Logging (prompt, tokens, cost, response time)
- PostgreSQL as a Conversation/Feedback Store
- User Feedback (thumbs up/down) and LLM-as-a-Judge Relevance Scoring
- Streamlit Monitoring Dashboard
- Docker Compose Stack (PostgreSQL, Grafana, Streamlit)
- Synthetic Data Generation for Dashboard Testing
- OpenTelemetry Tracing (see [`llm-zoomcamp-hw5/README.md`](llm-zoomcamp-hw5/README.md))

## Contents

### Course Assistant (`assistant.py`, `app.py`)

- `rag_helper.py` defines `RAGBase`: search (boosted, filtered by course) -> build context -> build prompt -> call the LLM
- `ingest.py` downloads the DataTalks.Club FAQ dataset and builds a MinSearch `Index` over it
- `metrics.py` defines `LLMCallRecord` (model, prompt, tokens, cost, response time, timestamp) and `RAGWithMetrics`, a subclass of `RAGBase` that times each LLM call, computes cost, and stores the resulting record on `self.last_call`
- `assistant.py` wires these together via `create_assistant()` and can be run standalone (`uv run python assistant.py "<question>"`), printing the answer and saving the conversation
- `app.py` is the Streamlit chat UI: asks a question, displays the answer with response time/tokens/cost, saves the conversation to PostgreSQL, collects thumbs up/down feedback, and scores relevance with an LLM judge

### Persistence (`db_init.py`, `db_save.py`, `db_query.py`, `db_feedback.py`)

- `db_init.py` holds `get_db_connection()` (reads `POSTGRES_HOST`/`DB`/`USER`/`PASSWORD` from the environment) and creates the `conversations` and `feedback` tables
- `db_save.py` inserts an `LLMCallRecord` into `conversations` and returns its id
- `db_feedback.py` inserts a feedback row (`user` thumbs up/down or `judge` relevance verdict) linked to a conversation
- `db_query.py` provides read queries used by the dashboard: recent conversations, aggregate `Stats` (count, avg response time, total cost, avg tokens), judge relevance distribution, and user feedback counts

### Judge (`judge.py`)

- `evaluate_relevance(question, answer)` calls the LLM with a structured `RelevanceVerdict` output (`RELEVANT` / `PARTLY_RELEVANT` / `NON_RELEVANT` + explanation), using the retrying structured-call helper from `evaluation_utils.py`

### Dashboard (`dashboard.py`)

A Streamlit dashboard reading directly from PostgreSQL via `db_query.py`:

- Summary metrics: total conversations, average response time, total cost, average tokens
- Cost and response time over time (line charts)
- Recent conversations (question/answer preview, time, cost)
- Judge relevance distribution (bar chart)
- User feedback totals (thumbs up vs. thumbs down)

### Synthetic Data (`generate_data.py`)

Generates fake `LLMCallRecord`s and feedback from a small set of sample questions/answers and inserts them continuously (one per second) so the dashboard has data to display without needing to chat manually.

### Deployment (`docker-compose.yaml`, `Dockerfile`, `Makefile`)

- `docker-compose.yaml` runs three services: `postgres` (backing store), `grafana` (included per the course setup, default admin login), and `streamlit` (the containerized `app.py`, built from `Dockerfile`)
- `Dockerfile` uses `uv sync --locked` against `pyproject.toml`/`uv.lock` and runs `streamlit run app.py`
- `Makefile` provides shortcuts: `make run` (run the assistant once from the CLI), `make chat` (launch the Streamlit app locally), `make network`/`make postgres` (run just a Postgres container in a Docker network, without Compose)

## Supporting Modules

| File | Purpose |
|---|---|
| `rag_helper.py` | `RAGBase` class: boosted/filtered search -> build context -> build prompt -> call LLM |
| `ingest.py` | Downloads the DataTalks.Club FAQ dataset and builds a MinSearch `Index` |
| `metrics.py` | `LLMCallRecord` dataclass and `RAGWithMetrics` (RAG + response time/cost logging) |
| `evaluation_utils.py` | Cost calculation, structured LLM calls with retry, `RAGWithUsage`, and `map_progress` for concurrent evaluation |

## Running Locally

> **Prerequisites:** Docker and Docker Compose installed, plus an OpenAI API key.

1. Create a `.env` file in `module-05-monitoring/` (git-ignored, never commit it) — see [`.env.example`](.env.example) for the required variables.
2. Start the stack: `docker compose up -d` (Postgres on `5432`, Grafana on `3000`, Streamlit on `8501`).
3. Initialize the database schema once: `uv run python db_init.py`.
4. Open the Streamlit app at [http://localhost:8501](http://localhost:8501) to chat, or run `uv run streamlit run dashboard.py` to view the monitoring dashboard.
5. Optionally run `uv run python generate_data.py` to populate the dashboard with simulated traffic.

## Generated Artifacts (not tracked in git)

- PostgreSQL data (`postgres_data` Docker volume) and Grafana data (`grafana_data` Docker volume)
- `__pycache__/`, `.venv/` — standard Python build artifacts

## Technologies Used

- Streamlit (chat app and dashboard)
- PostgreSQL + `psycopg` (conversation/feedback store)
- OpenAI API (`responses.create` / `responses.parse` for structured judge output)
- MinSearch (FAQ text search)
- Grafana (included in the Docker Compose stack)
- Docker & Docker Compose
- UV Package Manager
