# dlt Homework - Logfire Traces into DuckDB

This module instruments the Module 1 FAQ agent with [Logfire](https://logfire.dev)
(OpenTelemetry tracing for Pydantic AI), then uses [dlt](https://dlthub.com) to
pull the resulting spans out of Logfire and load them into DuckDB so they can
be queried with SQL.

## Topics Covered

- Instrumenting a Pydantic AI agent with Logfire (`logfire.instrument_pydantic_ai()`)
- Querying spans back out via `LogfireQueryClient`
- Loading semi-structured trace data into DuckDB with a dlt resource/pipeline
- Inspecting dlt's automatic schema flattening (nested attributes -> child tables)
- Diagnosing and fixing missing `gen_ai.usage.*` / `gen_ai.client.token.usage` telemetry

## Contents

### Agent (`agent.py`, `ingest.py`)

- `ingest.py`: `load_faq_data()` downloads the DataTalks.Club FAQ dataset; `build_index()` builds a MinSearch `Index` over it
- `agent.py`: defines `faq_agent`, a Pydantic AI `Agent` (`openai:gpt-5.4-mini`) with a `search` tool over the MinSearch index, and `SearchDeps`, the dependency container holding the index

### Trace Generation (`main.py`)

Configures Logfire (`logfire.configure()`, `logfire.instrument_pydantic_ai()`) and runs the agent once against a fixed question ("How do I run Ollama locally?"), producing an `invoke_agent` span, one `chat` span per LLM call, and an `execute_tool` span for each search call.

### Load Pipeline (`load_logfire.py`)

A dlt resource (`logfire_records`) that queries the last 7 days of spans from Logfire via `LogfireQueryClient.query_json_rows()` and yields them as rows. The dlt pipeline (`logfire_pipeline`) loads them into `logfire_pipeline.duckdb`, dataset `agent_traces`, with `write_disposition="replace"` - each run of `load_logfire.py` replaces the `records` table (and its flattened child tables) with the current 7-day window from Logfire.

### Diagnostics

| File | Purpose |
|---|---|
| `analyze_homework.py` | Table count and column listing for the `agent_traces` schema (dlt's flattened tables) |
| `find_token_columns.py` | Scans `information_schema` for any table/column with `usage`, `token`, or `attribute` in the name |
| `check_tokens_logfire.py` | Queries Logfire directly (not DuckDB) for recent `chat` spans and dumps their full `attributes` JSON, to inspect the raw telemetry schema before it's flattened by dlt |
| `check_agent_usage.py` | Runs the agent once in-process and prints `result.usage` (a `pydantic_ai.usage.RunUsage`) - the fastest way to confirm token accounting works without touching Logfire or DuckDB |
| `query_tokens.py` | Queries `logfire_pipeline.duckdb` for per-span and total `gen_ai.usage.input_tokens` / `output_tokens` across all loaded `chat` spans |

## Known Issue: Token Usage Was Reported as Zero

Every `chat` span's `gen_ai.usage.input_tokens` / `gen_ai.usage.output_tokens`
attributes (and the `gen_ai.client.token.usage` metric) were missing, even
though Logfire itself was receiving traces correctly.

**Root cause:** `pydantic-ai==2.8.0`'s `RequestUsage.extract()`
(`pydantic_ai/usage.py`) forwards every key returned by the `genai-prices`
package straight into `RequestUsage(**kwargs)`. `genai-prices==0.1.0` (which
satisfies pydantic-ai's own loose `genai-prices>=0.0.70` floor) introduced a
new field, `output_reasoning_tokens`, that `RequestUsage` doesn't accept.
The resulting `TypeError` is swallowed by a blanket `except Exception: pass`,
so extraction silently falls back to zero-token usage on every request -
confirmed by reproducing the exact `TypeError` live and by observing that the
raw OpenAI API response *did* contain correct usage the whole time.

**Fix:** pinned `genai-prices` to a version below the breaking release in
[`pyproject.toml`](pyproject.toml):

```toml
"genai-prices>=0.0.70,<0.1.0",
```

followed by `uv lock` / `uv sync` at the workspace root. No application or
library source was modified - this is a dependency-pin fix only.

## Running Locally

> **Prerequisites:** an OpenAI API key and a Logfire account (write token
> from the Logfire dashboard, read token from **Settings → Read tokens**).

1. Create a `.env` file in `dlt-homework/` (git-ignored, never commit it)
   with `OPENAI_API_KEY`, `LOGFIRE_TOKEN` (write), and `LOGFIRE_READ_TOKEN`.
2. Generate a trace: `uv run python main.py`
3. Verify the trace is queryable and carries real token usage:
   - Directly from Logfire: `uv run python check_tokens_logfire.py`
   - Or in-process, no Logfire round-trip needed: `uv run python check_agent_usage.py`
4. Load it into DuckDB: `uv run python load_logfire.py`
5. Inspect the loaded schema: `uv run python analyze_homework.py` and
   `uv run python find_token_columns.py`
6. Get token totals: `uv run python query_tokens.py`

## Generated Artifacts (not tracked in git)

- `logfire_pipeline.duckdb` - the DuckDB database dlt loads into
- `__pycache__/`, `.venv/` - standard Python build artifacts

## Technologies Used

- Pydantic AI (agent framework + OpenTelemetry instrumentation)
- Logfire (trace storage + `LogfireQueryClient` for read-back)
- dlt (`dlt[duckdb]`) - extraction/load pipeline
- DuckDB — local analytical database for querying loaded traces
- MinSearch (FAQ text search)
- UV Package Manager
